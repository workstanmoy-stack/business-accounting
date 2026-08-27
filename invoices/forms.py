from django import forms

from accounting.models import Account

from .models import Invoice, InvoiceItem, Payment


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice

        fields = [
            "customer",
            "issue_date",
            "due_date",
            "status",
            "notes",
        ]

        widgets = {
            "invoice_number": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "INV-0001",
                }
            ),
            "customer": forms.Select(
                attrs={
                    "class": "form-input",
                }
            ),
            "issue_date": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
                }
            ),
            "due_date": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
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


class InvoiceItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem

        fields = [
            "description",
            "quantity",
            "unit_price",
        ]

        widgets = {
            "description": forms.TextInput(
                attrs={
                    "class": "form-input item-description",
                    "placeholder": "Website development",
                }
            ),
            "quantity": forms.NumberInput(
                attrs={
                    "class": "form-input item-quantity",
                    "step": "0.01",
                    "min": "0.01",
                    "value": "1",
                }
            ),
            "unit_price": forms.NumberInput(
                attrs={
                    "class": "form-input item-price",
                    "step": "0.01",
                    "min": "0",
                }
            ),
        }


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment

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
                    "placeholder": "Transaction reference",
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
