from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .auth import authenticate, current_staff, login_staff, logout_staff, portal_home_url
from .i18n import LANGUAGES, get_lang, translate
from .otp import attempts_left, cancel_otp, get_verified_client, pending_otp, send_otp, verify_otp
from .booking import hold_is_active
from .models import Booking, Film
from .payments import complete_card_payment, start_card_payment
from .tickets import booking_id_from_token, booking_number, qr_svg, ticket_token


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


# ---------- Client OTP verification (FRC7) ----------

def _safe_next(request, default="/"):
    next_url = request.GET.get("next") or request.POST.get("next") or default
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return default
    return next_url


@never_cache
def verify(request):
    """Two steps on one page: 1) enter phone/email, 2) enter the 6-digit code."""
    next_url = _safe_next(request)
    if get_verified_client(request) is not None:
        return redirect(next_url)

    lang = get_lang(request)
    error = None
    notice = None
    demo_code = None

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "send":
            result = send_otp(request, request.POST.get("contact"))
            if result["ok"]:
                notice = translate("otp_sent_email" if result["kind"] == "email" else "otp_sent_phone", lang)
                demo_code = result["demo_code"]
            else:
                error = translate(result["error"], lang)
        elif action == "check":
            client, error_code = verify_otp(request, request.POST.get("code"))
            if client is not None:
                return redirect(next_url)
            error = translate(error_code, lang)
            if error_code == "otp_wrong":
                error = error.replace("{n}", str(attempts_left(request)))
        elif action == "restart":
            cancel_otp(request)

    return render(request, "core/verify.html", {
        "pending": pending_otp(request),
        "error": error,
        "notice": notice,
        "demo_code": demo_code,
        "next": next_url,
    })


# ---------- Payment return, failure and tickets (FRC8, FRC10) ----------

@never_cache
def payment_return(request):
    booking, error = complete_card_payment(request, request.GET.get("result", ""))
    if error is None:
        return redirect(reverse("ticket", args=[ticket_token(booking)]) + "?new=1")
    can_retry = booking is not None and error == "declined" and hold_is_active(booking)
    return render(request, "core/payment_failed.html", {
        "error_key": {"declined": "pay_declined", "expired": "pay_expired"}.get(error, "pay_bad"),
        "retry_token": ticket_token(booking) if can_retry else None,
    })


def retry_payment(request, token):
    booking = Booking.objects.filter(id=booking_id_from_token(token), status="HELD").first()
    if booking is None or not hold_is_active(booking):
        return render(request, "core/payment_failed.html", {"error_key": "pay_expired"})
    return start_card_payment(request, booking)


def ticket(request, token):
    booking = (Booking.objects.select_related("showing__film", "showing__hall", "client")
               .filter(id=booking_id_from_token(token)).first())
    if booking is None:
        raise Http404
    tickets = booking.tickets.select_related("seat").order_by("seat__row", "seat__number")
    return render(request, "core/ticket.html", {
        "booking": booking,
        "number": booking_number(booking),
        "tickets": [{"ticket": t, "qr": qr_svg(t.qr_code)} for t in tickets],
        "is_new": request.GET.get("new") == "1",
        "emailed": "@" in booking.client.phone_or_email,
    })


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
        elif request.GET.get("auto_checkout"):
            notice = "You were checked out automatically one hour after your shift ended. Please log in again."
        elif request.GET.get("logged_out"):
            notice = "You have been logged out."

    return render(request, "core/login.html", {"username": username, "error": error, "notice": notice})


@require_POST
def staff_logout(request):
    logout_staff(request)
    return redirect(reverse("staff_login") + "?logged_out=1")
