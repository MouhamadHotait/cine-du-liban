from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .auth import authenticate, current_staff, login_staff, logout_staff, portal_home_url
from .i18n import LANGUAGES
from .models import Film


def home(request):
    # Temporary home page; Reina replaces it with the full film pages (FRC1–FRC3).
    return render(request, "core/home.html", {
        "now_showing": Film.objects.filter(status="NOW").order_by("title"),
        "coming_soon": Film.objects.filter(status="SOON").order_by("release_date"),
    })


def set_language(request, code):
    if code in LANGUAGES:
        request.session["lang"] = code
    next_url = request.GET.get("next", "/")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = "/"
    return redirect(next_url)


# ---------- Staff / administrator login (FRA1, FRS1, NFR7, NFR9) ----------

LOGIN_ERRORS = {
    "invalid": "Wrong username or password.",
    "locked": "This account is locked for 15 minutes after 5 failed attempts.",
    "inactive": "This account has been deactivated. Please contact the administrator.",
}


@never_cache
def staff_login(request):
    error = None
    notice = None
    username = ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        staff, error_code = authenticate(username, password)
        if error_code:
            error = LOGIN_ERRORS[error_code]
        else:
            # If someone else was still logged in on this browser, log them out first.
            if current_staff(request, touch=False) is not None:
                logout_staff(request)
            login_staff(request, staff)
            next_url = request.GET.get("next", "")
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect(portal_home_url(staff))
    else:
        staff = current_staff(request)
        if staff is not None:
            return redirect(portal_home_url(staff))
        if request.session.pop("session_expired", False):
            notice = "Your session ended after 30 minutes without activity. Please log in again."
        elif request.GET.get("logged_out"):
            notice = "You have been logged out."

    return render(request, "core/login.html", {"username": username, "error": error, "notice": notice})


@require_POST
def staff_logout(request):
    logout_staff(request)
    return redirect(reverse("staff_login") + "?logged_out=1")
