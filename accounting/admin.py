from django.contrib import admin
from .models import Category, Account, Expense, Transaction
from .models import Expense, ExpensePayment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category_type",
    )

    list_filter = ("category_type",)

    search_fields = ("name",)


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "account_type",
        "opening_balance",
        "created_at",
    )

    list_filter = ("account_type",)

    search_fields = ("name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "transaction_type",
        "category",
        "account",
        "amount",
        "description",
        "date",
        "created_at",
    )

    list_filter = (
        "transaction_type",
        "category",
        "account",
        "date",
    )

    search_fields = ("description",)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = (
        "expense_number",
        "vendor",
        "category",
        "amount",
        "expense_date",
        "status",
    )

    list_filter = (
        "status",
        "category",
        "expense_date",
    )

    search_fields = (
        "expense_number",
        "description",
        "vendor__name",
    )


@admin.register(ExpensePayment)
class ExpensePaymentAdmin(admin.ModelAdmin):
    list_display = (
        "expense",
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
        "expense__expense_number",
        "reference",
    )
