from django.shortcuts import render
from accounting.models import Account, Expense, Transaction
from django.db.models import Sum


def dashboard(request):

    total_income = (
        Transaction.objects.filter(transaction_type="income").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    total_expenses = (
        Transaction.objects.filter(transaction_type="expense").aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    net_profit = total_income - total_expenses

    cash_balance = sum(account.current_balance for account in Account.objects.all())

    outstanding_expenses = sum(
        expense.amount_due for expense in Expense.objects.filter(status="unpaid")
    )

    recent_transactions = Transaction.objects.select_related(
        "category",
        "account",
    ).order_by(
        "-date",
        "-created_at",
    )[:8]

    return render(
        request,
        "dashboard.html",
        {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_profit": net_profit,
            "cash_balance": cash_balance,
            "outstanding_expenses": outstanding_expenses,
            "recent_transactions": recent_transactions,
        },
    )
