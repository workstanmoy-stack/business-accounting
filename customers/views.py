from django.shortcuts import render, redirect, get_object_or_404

from .models import Customer, Vendor
from .forms import CustomerForm, VendorForm


def customer_list(request):

    customers = Customer.objects.all()

    search = request.GET.get("search", "")

    if search:
        customers = customers.filter(name__icontains=search)

    return render(
        request,
        "customers/customers.html",
        {
            "customers": customers,
            "search": search,
        },
    )


def create_customer(request):

    if request.method == "POST":
        form = CustomerForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect("customer_list")

    else:
        form = CustomerForm()

    return render(
        request,
        "customers/customer_form.html",
        {
            "form": form,
            "title": "Add Customer",
            "description": "Create a new customer.",
        },
    )


def edit_customer(request, customer_id):

    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            form.save()

            return redirect("customer_list")

    else:
        form = CustomerForm(instance=customer)

    return render(
        request,
        "customers/customer_form.html",
        {
            "form": form,
            "title": "Edit Customer",
            "description": "Update customer information.",
        },
    )


def delete_customer(request, customer_id):

    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == "POST":
        customer.delete()

        return redirect("customer_list")

    return render(
        request,
        "customers/delete_customer.html",
        {
            "customer": customer,
        },
    )


def vendor_list(request):

    vendors = Vendor.objects.all()

    search = request.GET.get("search", "")

    if search:
        vendors = vendors.filter(name__icontains=search)

    return render(
        request,
        "customers/vendors.html",
        {
            "vendors": vendors,
            "search": search,
        },
    )


def create_vendor(request):

    if request.method == "POST":
        form = VendorForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect("vendor_list")

    else:
        form = VendorForm()

    return render(
        request,
        "customers/vendor_form.html",
        {
            "form": form,
            "title": "Add Vendor",
            "description": "Create a new vendor.",
        },
    )


def edit_vendor(request, vendor_id):

    vendor = get_object_or_404(Vendor, id=vendor_id)

    if request.method == "POST":
        form = VendorForm(request.POST, instance=vendor)

        if form.is_valid():
            form.save()

            return redirect("vendor_list")

    else:
        form = VendorForm(instance=vendor)

    return render(
        request,
        "customers/vendor_form.html",
        {
            "form": form,
            "title": "Edit Vendor",
            "description": "Update vendor information.",
        },
    )


def delete_vendor(request, vendor_id):

    vendor = get_object_or_404(Vendor, id=vendor_id)

    if request.method == "POST":
        vendor.delete()

        return redirect("vendor_list")

    return render(
        request,
        "customers/delete_vendor.html",
        {
            "vendor": vendor,
        },
    )
