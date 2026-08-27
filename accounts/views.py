from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.shortcuts import redirect, render


def login_page(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    return render(
        request,
        "accounts/login.html",
    )


@login_required
def logout_user(request):
    if request.method == "POST":
        logout(request)

    return redirect("login")
