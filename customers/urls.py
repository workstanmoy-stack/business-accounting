from django.urls import path

from . import views


urlpatterns = [
    path(
        "customers/",
        views.customer_list,
        name="customer_list",
    ),
    path(
        "customers/new/",
        views.create_customer,
        name="create_customer",
    ),
    path(
        "customers/<int:customer_id>/edit/",
        views.edit_customer,
        name="edit_customer",
    ),
    path(
        "customers/<int:customer_id>/delete/",
        views.delete_customer,
        name="delete_customer",
    ),
    path(
        "vendors/",
        views.vendor_list,
        name="vendor_list",
    ),
    path(
        "vendors/new/",
        views.create_vendor,
        name="create_vendor",
    ),
    path(
        "vendors/<int:vendor_id>/edit/",
        views.edit_vendor,
        name="edit_vendor",
    ),
    path(
        "vendors/<int:vendor_id>/delete/",
        views.delete_vendor,
        name="delete_vendor",
    ),
]
