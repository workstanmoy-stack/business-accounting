from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounting.models import Category, Transaction

from .forms import InvoiceForm, InvoiceItemForm, PaymentForm
from .models import Invoice, InvoiceItem


def invoice_list(request):

    today = date.today()

    Invoice.objects.filter(
        due_date__lt=today,
        status__in=["draft", "sent"],
    ).update(status="overdue")

    invoices = Invoice.objects.select_related("customer").prefetch_related(
        "items", "payments"
    )

    invoices = Invoice.objects.select_related("customer").prefetch_related(
        "items", "payments"
    )

    search = request.GET.get("search", "")
    status = request.GET.get("status", "")

    if search:
        invoices = invoices.filter(invoice_number__icontains=search) | invoices.filter(
            customer__name__icontains=search
        )

    if status:
        invoices = invoices.filter(status=status)

    return render(
        request,
        "invoices/invoices.html",
        {
            "invoices": invoices,
            "search": search,
            "status": status,
        },
    )


@transaction.atomic
def create_invoice(request):
    if request.method == "POST":
        form = InvoiceForm(request.POST)

        descriptions = request.POST.getlist("item_description")
        quantities = request.POST.getlist("item_quantity")
        prices = request.POST.getlist("item_price")

        # Validate that at least one complete item exists
        valid_items = []

        for description, quantity, price in zip(
            descriptions,
            quantities,
            prices,
        ):
            description = description.strip()

            if not description or not quantity or not price:
                continue

            try:
                quantity_value = Decimal(quantity)
                price_value = Decimal(price)

                if quantity_value <= 0 or price_value < 0:
                    continue

            except (InvalidOperation, ValueError):
                continue

            valid_items.append((description, quantity_value, price_value))

        if not valid_items:
            form.add_error(
                None,
                "Please add at least one valid invoice item.",
            )

        if form.is_valid() and valid_items:
            invoice = form.save(commit=False)

            # Generate invoice number
            last_invoice = Invoice.objects.order_by("-id").first()

            if last_invoice:
                try:
                    last_number = int(last_invoice.invoice_number.replace("INV-", ""))
                except ValueError:
                    last_number = 0
            else:
                last_number = 0

            invoice.invoice_number = f"INV-{last_number + 1:04d}"
            invoice.save()

            # Create invoice items
            for description, quantity, price in valid_items:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    description=description,
                    quantity=quantity,
                    unit_price=price,
                )

            return redirect(
                "invoice_detail",
                invoice_id=invoice.id,
            )

    else:
        form = InvoiceForm()

    return render(
        request,
        "invoices/invoice_form.html",
        {
            "form": form,
            "title": "Create Invoice",
        },
    )


def invoice_detail(request, invoice_id):

    invoice = get_object_or_404(
        Invoice.objects.select_related("customer").prefetch_related(
            "items", "payments"
        ),
        id=invoice_id,
    )

    return render(
        request,
        "invoices/invoice_detail.html",
        {
            "invoice": invoice,
        },
    )


@transaction.atomic
def edit_invoice(request, invoice_id):
    invoice = get_object_or_404(
        Invoice.objects.prefetch_related("items"),
        id=invoice_id,
    )

    # Paid invoices should not be changed.
    if invoice.status == "paid":
        messages.error(
            request,
            "Paid invoices cannot be edited.",
        )

        return redirect(
            "invoice_detail",
            invoice_id=invoice.id,
        )

    if request.method == "POST":
        form = InvoiceForm(
            request.POST,
            instance=invoice,
        )

        descriptions = request.POST.getlist("item_description")
        quantities = request.POST.getlist("item_quantity")
        prices = request.POST.getlist("item_price")

        valid_items = []

        for description, quantity, price in zip(
            descriptions,
            quantities,
            prices,
        ):
            description = description.strip()

            if not description or not quantity or not price:
                continue

            try:
                quantity_value = Decimal(quantity)
                price_value = Decimal(price)

                if quantity_value <= 0 or price_value < 0:
                    continue

            except (InvalidOperation, ValueError):
                continue

            valid_items.append((description, quantity_value, price_value))

        if not valid_items:
            form.add_error(
                None,
                "Please add at least one valid invoice item.",
            )

        if form.is_valid() and valid_items:
            # Update invoice details
            form.save()

            # Replace existing items with the edited items
            invoice.items.all().delete()

            for description, quantity, price in valid_items:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    description=description,
                    quantity=quantity,
                    unit_price=price,
                )

            messages.success(
                request,
                "Invoice updated successfully.",
            )

            return redirect(
                "invoice_detail",
                invoice_id=invoice.id,
            )

    else:
        form = InvoiceForm(
            instance=invoice,
        )

    return render(
        request,
        "invoices/invoice_form.html",
        {
            "form": form,
            "title": "Edit Invoice",
            "invoice": invoice,
        },
    )


def delete_invoice(request, invoice_id):

    invoice = get_object_or_404(
        Invoice,
        id=invoice_id,
    )

    # Don't delete invoices that have money attached to them.

    if invoice.amount_paid > 0:
        messages.error(
            request,
            "Invoices with payments cannot be deleted.",
        )

        return redirect(
            "invoice_detail",
            invoice_id=invoice.id,
        )

    if request.method == "POST":
        invoice.delete()

        return redirect("invoice_list")

    return render(
        request,
        "invoices/delete_invoice.html",
        {
            "invoice": invoice,
        },
    )


@transaction.atomic
def record_payment(request, invoice_id):

    invoice = get_object_or_404(
        Invoice,
        id=invoice_id,
    )

    # Cancelled invoices cannot receive money.

    if invoice.status == "cancelled":
        messages.error(
            request,
            "Cancelled invoices cannot receive payments.",
        )

        return redirect(
            "invoice_detail",
            invoice_id=invoice.id,
        )

    # Already fully paid.

    if invoice.amount_due <= 0:
        messages.info(
            request,
            "This invoice has already been fully paid.",
        )

        return redirect(
            "invoice_detail",
            invoice_id=invoice.id,
        )

    if request.method == "POST":
        form = PaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)

            payment.invoice = invoice

            # Never allow overpayment.

            if payment.amount > invoice.amount_due:
                form.add_error(
                    "amount",
                    ("Payment cannot be greater than the outstanding amount."),
                )

            else:
                payment.save()

                # Get/create the accounting category.

                income_category, _ = Category.objects.get_or_create(
                    name="Invoice Payment",
                    category_type="income",
                )

                # Create exactly one ledger transaction
                # for this payment.

                Transaction.objects.create(
                    transaction_type="income",
                    category=income_category,
                    account=payment.account,
                    amount=payment.amount,
                    description=(f"Payment for {invoice.invoice_number}"),
                    date=payment.payment_date,
                    source_type="invoice_payment",
                    source_id=payment.id,
                )

                # Recalculate after saving payment.

                remaining = invoice.amount_due

                if remaining <= 0:
                    invoice.status = "paid"

                elif invoice.status == "draft":
                    invoice.status = "sent"

                invoice.save(update_fields=["status"])

                messages.success(
                    request,
                    "Payment recorded successfully.",
                )

                return redirect(
                    "invoice_detail",
                    invoice_id=invoice.id,
                )

    else:
        form = PaymentForm()

        form.fields["amount"].initial = invoice.amount_due

    return render(
        request,
        "invoices/payment_form.html",
        {
            "form": form,
            "invoice": invoice,
        },
    )
