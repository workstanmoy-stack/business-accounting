from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.invoice_list,
        name="invoice_list",
    ),
    path(
        "new/",
        views.create_invoice,
        name="create_invoice",
    ),
    path(
        "<int:invoice_id>/",
        views.invoice_detail,
        name="invoice_detail",
    ),
    path(
        "<int:invoice_id>/edit/",
        views.edit_invoice,
        name="edit_invoice",
    ),
    path(
        "<int:invoice_id>/delete/",
        views.delete_invoice,
        name="delete_invoice",
    ),
    path(
        "<int:invoice_id>/payment/",
        views.record_payment,
        name="record_payment",
    ),
]
