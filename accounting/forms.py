from django import forms
from .models import Expense, Transaction, Category, Account
from .models import (
    Expense,
    ExpensePayment,
    Category,
    Account,
)


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account

        fields = [
            "name",
            "account_type",
            "opening_balance",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "e.g. HDFC Bank",
                }
            ),
            "account_type": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "opening_balance": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "0.00",
                    "step": "0.01",
                }
            ),
        }


class ExpensePaymentForm(forms.ModelForm):
    class Meta:
        model = ExpensePayment

        fields = [
            "account",
            "amount",
            "payment_date",
            "reference",
            "notes",
        ]

        widgets = {
            "account": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "amount": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
            "payment_date": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
                }
            ),
            "reference": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Payment reference",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "rows": 3,
                    "placeholder": "Optional notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["account"].queryset = Account.objects.order_by("name")


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction

        fields = [
            "date",
            "description",
            "transaction_type",
            "category",
            "account",
            "amount",
        ]

        widgets = {
            "date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-input",
                }
            ),
            "description": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "e.g. Website project",
                }
            ),
            "transaction_type": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "category": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "account": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "amount": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = Category.objects.order_by(
            "category_type", "name"
        )

        self.fields["account"].queryset = Account.objects.order_by("name")


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense

        fields = [
            "vendor",
            "category",
            "account",
            "amount",
            "expense_date",
            "description",
            "status",
            "notes",
        ]

        widgets = {
            "vendor": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "category": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "account": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "amount": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "step": "0.01",
                    "min": "0.01",
                    "placeholder": "0.00",
                }
            ),
            "expense_date": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
                }
            ),
            "description": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Office rent",
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "rows": 4,
                    "placeholder": "Optional notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = Category.objects.filter(
            category_type="expense"
        ).order_by("name")

        self.fields["account"].queryset = Account.objects.order_by("name")


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category

        fields = [
            "name",
            "category_type",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "e.g. Office Supplies",
                }
            ),
            "category_type": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
        }
