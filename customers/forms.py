from django import forms

from .models import Customer, Vendor


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer

        fields = [
            "name",
            "email",
            "phone",
            "address",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Customer name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "customer@example.com",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "+91 9876543210",
                }
            ),
            "address": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "placeholder": "Customer address",
                    "rows": 3,
                }
            ),
        }


class VendorForm(forms.ModelForm):
    class Meta:
        model = Vendor

        fields = [
            "name",
            "email",
            "phone",
            "address",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Vendor name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "vendor@example.com",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "+91 9876543210",
                }
            ),
            "address": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "placeholder": "Vendor address",
                    "rows": 3,
                }
            ),
        }
