from django.contrib import admin

from .models import Invoice, InvoiceItem, Payment


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem

    extra = 1


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number",
        "customer",
        "issue_date",
        "due_date",
        "status",
        "subtotal",
        "amount_paid",
        "amount_due",
    )

    list_filter = (
        "status",
        "issue_date",
        "due_date",
    )

    search_fields = (
        "invoice_number",
        "customer__name",
    )

    inlines = [
        InvoiceItemInline,
    ]


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = (
        "invoice",
        "description",
        "quantity",
        "unit_price",
        "total",
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "invoice",
        "account",
        "amount",
        "payment_date",
        "reference",
    )

    list_filter = (
        "payment_date",
        "account",
    )

    search_fields = (
        "invoice__invoice_number",
        "reference",
    )
