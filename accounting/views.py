from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    AccountForm,
    CategoryForm,
    ExpenseForm,
    ExpensePaymentForm,
    TransactionForm,
)
from .models import Account, Category, Expense, ExpensePayment, Transaction
from datetime import date, timedelta

from .models import Account, Category, Expense, ExpensePayment, Transaction

from invoices.models import Invoice


def receivables(request):

    today = date.today()

    invoices = (
        Invoice.objects.select_related("customer")
        .prefetch_related("payments", "items")
        .exclude(status="cancelled")
        .order_by("due_date")
    )

    outstanding_invoices = []

    for invoice in invoices:
        if invoice.amount_due <= 0:
            continue

        if invoice.due_date < today:
            invoice.is_overdue = True
            invoice.days_overdue = (today - invoice.due_date).days
        else:
            invoice.is_overdue = False
            invoice.days_overdue = 0

        outstanding_invoices.append(invoice)

    total_outstanding = sum(invoice.amount_due for invoice in outstanding_invoices)

    total_overdue = sum(
        invoice.amount_due for invoice in outstanding_invoices if invoice.is_overdue
    )

    current = sum(
        invoice.amount_due for invoice in outstanding_invoices if not invoice.is_overdue
    )

    overdue_1_30 = sum(
        invoice.amount_due
        for invoice in outstanding_invoices
        if 1 <= invoice.days_overdue <= 30
    )

    overdue_31_60 = sum(
        invoice.amount_due
        for invoice in outstanding_invoices
        if 31 <= invoice.days_overdue <= 60
    )

    overdue_61_90 = sum(
        invoice.amount_due
        for invoice in outstanding_invoices
        if 61 <= invoice.days_overdue <= 90
    )

    overdue_90_plus = sum(
        invoice.amount_due
        for invoice in outstanding_invoices
        if invoice.days_overdue > 90
    )

    return render(
        request,
        "accounting/receivables.html",
        {
            "invoices": outstanding_invoices,
            "total_outstanding": total_outstanding,
            "total_overdue": total_overdue,
            "current": current,
            "overdue_1_30": overdue_1_30,
            "overdue_31_60": overdue_31_60,
            "overdue_61_90": overdue_61_90,
            "overdue_90_plus": overdue_90_plus,
            "today": today,
        },
    )


@transaction.atomic
def record_expense_payment(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
    )

    if expense.status == "cancelled":
        messages.error(
            request,
            "Cancelled expenses cannot receive payments.",
        )

        return redirect("expense_list")

    amount_paid = expense.payments.aggregate(total=Sum("amount"))["total"] or 0

    amount_due = expense.amount - amount_paid

    if amount_due <= 0:
        messages.info(
            request,
            "This expense has already been fully paid.",
        )

        return redirect("expense_list")

    if request.method == "POST":
        form = ExpensePaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)

            payment.expense = expense

            if payment.amount > amount_due:
                form.add_error(
                    "amount",
                    "Payment cannot be greater than the outstanding amount.",
                )

            else:
                payment.save()

                Transaction.objects.create(
                    transaction_type="expense",
                    category=expense.category,
                    account=payment.account,
                    amount=payment.amount,
                    description=(f"Payment for {expense.expense_number}"),
                    date=payment.payment_date,
                    source_type="expense_payment",
                    source_id=payment.id,
                )

                new_amount_paid = amount_paid + payment.amount

                expense.account = payment.account

                if new_amount_paid >= expense.amount:
                    expense.status = "paid"

                else:
                    expense.status = "unpaid"

                expense.save(
                    update_fields=[
                        "status",
                        "account",
                    ]
                )

                messages.success(
                    request,
                    "Expense payment recorded successfully.",
                )

                return redirect("expense_list")

    else:
        form = ExpensePaymentForm()

        form.fields["amount"].initial = amount_due

    return render(
        request,
        "accounting/expense_payment_form.html",
        {
            "form": form,
            "expense": expense,
            "amount_paid": amount_paid,
            "amount_due": amount_due,
        },
    )


def create_transaction(request):

    if request.method == "POST":
        form = TransactionForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect("dashboard")

    else:
        form = TransactionForm()

    return render(
        request,
        "accounting/create_transaction.html",
        {
            "form": form,
        },
    )


def transaction_list(request):

    transactions = Transaction.objects.select_related(
        "category",
        "account",
    ).order_by(
        "-date",
        "-created_at",
    )

    search = request.GET.get(
        "search",
        "",
    )

    transaction_type = request.GET.get(
        "type",
        "",
    )

    if search:
        transactions = transactions.filter(description__icontains=search)

    if transaction_type in [
        "income",
        "expense",
    ]:
        transactions = transactions.filter(transaction_type=transaction_type)

    return render(
        request,
        "accounting/transactions.html",
        {
            "transactions": transactions,
            "search": search,
            "transaction_type": transaction_type,
        },
    )


def edit_transaction(
    request,
    transaction_id,
):

    transaction = get_object_or_404(
        Transaction,
        id=transaction_id,
    )

    # Automatically-created transactions
    # should not be edited manually.

    if transaction.source_type != "manual":
        messages.error(
            request,
            "This transaction was created automatically and cannot be edited here.",
        )

        return redirect("transaction_list")

    if request.method == "POST":
        form = TransactionForm(
            request.POST,
            instance=transaction,
        )

        if form.is_valid():
            form.save()

            return redirect("transaction_list")

    else:
        form = TransactionForm(
            instance=transaction,
        )

    return render(
        request,
        "accounting/edit_transaction.html",
        {
            "form": form,
            "transaction": transaction,
        },
    )


def delete_transaction(
    request,
    transaction_id,
):

    transaction = get_object_or_404(
        Transaction,
        id=transaction_id,
    )

    if transaction.source_type != "manual":
        messages.error(
            request,
            "Automatically-created transactions cannot be deleted here.",
        )

        return redirect("transaction_list")

    if request.method == "POST":
        transaction.delete()

        return redirect("transaction_list")

    return render(
        request,
        "accounting/delete_transaction.html",
        {
            "transaction": transaction,
        },
    )


def category_list(request):

    categories = Category.objects.all().order_by("name")

    return render(
        request,
        "accounting/categories.html",
        {
            "categories": categories,
        },
    )


def create_category(request):

    if request.method == "POST":
        form = CategoryForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Category created successfully.",
            )

            return redirect("category_list")

    else:
        form = CategoryForm()

    return render(
        request,
        "accounting/category_form.html",
        {
            "form": form,
            "title": "Add Category",
        },
    )


def edit_category(request, category_id):

    category = get_object_or_404(
        Category,
        id=category_id,
    )

    if request.method == "POST":
        form = CategoryForm(
            request.POST,
            instance=category,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Category updated successfully.",
            )

            return redirect("category_list")

    else:
        form = CategoryForm(
            instance=category,
        )

    return render(
        request,
        "accounting/category_form.html",
        {
            "form": form,
            "title": "Edit Category",
        },
    )


def delete_category(request, category_id):

    category = get_object_or_404(
        Category,
        id=category_id,
    )

    if request.method == "POST":
        category.delete()

        messages.success(
            request,
            "Category deleted successfully.",
        )

        return redirect("category_list")

    return render(
        request,
        "accounting/category_confirm_delete.html",
        {
            "category": category,
        },
    )


def account_list(request):

    accounts = Account.objects.all()

    return render(
        request,
        "accounting/accounts.html",
        {
            "accounts": accounts,
        },
    )


def create_account(request):

    if request.method == "POST":
        form = AccountForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Account created successfully.",
            )

            return redirect("account_list")

    else:
        form = AccountForm()

    return render(
        request,
        "accounting/account_form.html",
        {
            "form": form,
            "title": "Add Account",
        },
    )


def edit_account(request, account_id):

    account = get_object_or_404(
        Account,
        id=account_id,
    )

    if request.method == "POST":
        form = AccountForm(
            request.POST,
            instance=account,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Account updated successfully.",
            )

            return redirect("account_list")

    else:
        form = AccountForm(
            instance=account,
        )

    return render(
        request,
        "accounting/account_form.html",
        {
            "form": form,
            "title": "Edit Account",
            "account": account,
        },
    )


def delete_account(request, account_id):

    account = get_object_or_404(
        Account,
        id=account_id,
    )

    if request.method == "POST":
        account.delete()

        messages.success(
            request,
            "Account deleted successfully.",
        )

        return redirect("account_list")

    return render(
        request,
        "accounting/account_confirm_delete.html",
        {
            "account": account,
        },
    )


def expense_list(request):

    expenses = Expense.objects.select_related(
        "vendor",
        "category",
        "account",
    )

    search = request.GET.get(
        "search",
        "",
    )

    status = request.GET.get(
        "status",
        "",
    )

    if search:
        expenses = (
            expenses.filter(description__icontains=search)
            | expenses.filter(expense_number__icontains=search)
            | expenses.filter(vendor__name__icontains=search)
        )

    if status:
        expenses = expenses.filter(status=status)

    return render(
        request,
        "accounting/expenses.html",
        {
            "expenses": expenses,
            "search": search,
            "status": status,
        },
    )


def create_expense(request):

    if request.method == "POST":
        form = ExpenseForm(request.POST)

        if form.is_valid():
            expense = form.save(commit=False)

            last_expense = Expense.objects.order_by("-id").first()

            if last_expense:
                try:
                    last_number = int(last_expense.expense_number.replace("EXP-", ""))

                except ValueError:
                    last_number = 0

            else:
                last_number = 0

            expense.expense_number = f"EXP-{last_number + 1:04d}"

            expense.save()

            return redirect("expense_list")

    else:
        form = ExpenseForm()

    return render(
        request,
        "accounting/expense_form.html",
        {
            "form": form,
            "title": "Record Expense",
        },
    )


def edit_expense(
    request,
    expense_id,
):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
    )

    if request.method == "POST":
        form = ExpenseForm(
            request.POST,
            instance=expense,
        )

        if form.is_valid():
            form.save()

            return redirect("expense_list")

    else:
        form = ExpenseForm(
            instance=expense,
        )

    return render(
        request,
        "accounting/expense_form.html",
        {
            "form": form,
            "title": "Edit Expense",
            "expense": expense,
        },
    )


def delete_expense(
    request,
    expense_id,
):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
    )

    if request.method == "POST":
        expense.delete()

        return redirect("expense_list")

    return render(
        request,
        "accounting/delete_expense.html",
        {
            "expense": expense,
        },
    )


# =========================================================
# REPORTS
# =========================================================


def profit_loss(request):

    income = (
        Transaction.objects.filter(transaction_type="income").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    expenses = (
        Transaction.objects.filter(transaction_type="expense").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    profit = income - expenses

    income_by_category = (
        Transaction.objects.filter(transaction_type="income")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    expenses_by_category = (
        Transaction.objects.filter(transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    return render(
        request,
        "accounting/profit_loss.html",
        {
            "income": income,
            "expenses": expenses,
            "profit": profit,
            "income_by_category": income_by_category,
            "expenses_by_category": expenses_by_category,
        },
    )


def cash_flow(request):

    income = (
        Transaction.objects.filter(transaction_type="income").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    expenses = (
        Transaction.objects.filter(transaction_type="expense").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    net_cash_flow = income - expenses

    accounts = Account.objects.all()

    return render(
        request,
        "accounting/cash_flow.html",
        {
            "income": income,
            "expenses": expenses,
            "net_cash_flow": net_cash_flow,
            "accounts": accounts,
        },
    )


def account_statement(
    request,
    account_id,
):

    account = get_object_or_404(
        Account,
        id=account_id,
    )

    transactions = (
        Transaction.objects.filter(account=account)
        .select_related("category")
        .order_by(
            "date",
            "created_at",
        )
    )

    running_balance = account.opening_balance

    statement = []

    for item in transactions:
        if item.transaction_type == "income":
            running_balance += item.amount

        else:
            running_balance -= item.amount

        statement.append(
            {
                "transaction": item,
                "balance": running_balance,
            }
        )

    return render(
        request,
        "accounting/account_statement.html",
        {
            "account": account,
            "statement": statement,
            "opening_balance": account.opening_balance,
            "current_balance": account.current_balance,
        },
    )


def outstanding_expenses(request):

    expenses = Expense.objects.select_related(
        "vendor",
        "category",
    ).filter(status="unpaid")

    total_outstanding = sum(expense.amount_due for expense in expenses)

    return render(
        request,
        "accounting/outstanding_expenses.html",
        {
            "expenses": expenses,
            "total_outstanding": total_outstanding,
        },
    )


def get_report_dates(request):
    period = request.GET.get("period", "all")

    today = date.today()

    if period == "month":
        start_date = today.replace(day=1)
        end_date = today

    elif period == "last_month":
        first_this_month = today.replace(day=1)
        end_date = first_this_month - timedelta(days=1)
        start_date = end_date.replace(day=1)

    elif period == "quarter":
        quarter = (today.month - 1) // 3
        start_date = date(
            today.year,
            quarter * 3 + 1,
            1,
        )
        end_date = today

    elif period == "year":
        start_date = date(
            today.year,
            1,
            1,
        )
        end_date = today

    elif period == "custom":
        start_value = request.GET.get("start")
        end_value = request.GET.get("end")

        try:
            start_date = date.fromisoformat(start_value)

            end_date = date.fromisoformat(end_value)

        except (TypeError, ValueError):
            start_date = None
            end_date = None

    else:
        start_date = None
        end_date = None

    return period, start_date, end_date


def profit_loss(request):

    period, start_date, end_date = get_report_dates(request)

    transactions = Transaction.objects.all()

    if start_date:
        transactions = transactions.filter(date__gte=start_date)

    if end_date:
        transactions = transactions.filter(date__lte=end_date)

    income = (
        transactions.filter(transaction_type="income").aggregate(total=Sum("amount"))[
            "total"
        ]
        or 0
    )

    expenses = (
        transactions.filter(transaction_type="expense").aggregate(total=Sum("amount"))[
            "total"
        ]
        or 0
    )

    profit = income - expenses

    income_by_category = (
        transactions.filter(transaction_type="income")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    expenses_by_category = (
        transactions.filter(transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    return render(
        request,
        "accounting/profit_loss.html",
        {
            "income": income,
            "expenses": expenses,
            "profit": profit,
            "income_by_category": income_by_category,
            "expenses_by_category": expenses_by_category,
            "period": period,
            "start_date": start_date,
            "end_date": end_date,
        },
    )


def cash_flow(request):

    period, start_date, end_date = get_report_dates(request)

    transactions = Transaction.objects.all()

    if start_date:
        transactions = transactions.filter(date__gte=start_date)

    if end_date:
        transactions = transactions.filter(date__lte=end_date)

    income = (
        transactions.filter(transaction_type="income").aggregate(total=Sum("amount"))[
            "total"
        ]
        or 0
    )

    expenses = (
        transactions.filter(transaction_type="expense").aggregate(total=Sum("amount"))[
            "total"
        ]
        or 0
    )

    net_cash_flow = income - expenses

    accounts = Account.objects.all()

    return render(
        request,
        "accounting/cash_flow.html",
        {
            "income": income,
            "expenses": expenses,
            "net_cash_flow": net_cash_flow,
            "accounts": accounts,
            "period": period,
            "start_date": start_date,
            "end_date": end_date,
        },
    )
