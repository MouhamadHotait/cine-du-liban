"""
OTP Verification (Phase III, FRC7).

  - A 6-digit code is sent to the client's email (or phone).
  - The code is valid for 5 minutes, with at most 3 attempts.
  - Once verified, the client stays verified for the rest of the visit
    (until the browser is closed), so bookings, feedback, votes and messages
    in the same visit do not ask again.

How teammates use it:

    from core.otp import otp_required, get_verified_client

    @otp_required                   # sends the client to the OTP page first, then back
    def submit_feedback(request):
        client = get_verified_client(request)   # core.models.Client
        ...

    # Or check without redirecting:
    client = get_verified_client(request)       # None if not verified in this visit
"""
import re
import secrets
from datetime import datetime, timedelta
from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from .i18n import get_lang, translate
from .models import Client
from .notify import send_email

OTP_VALID_MINUTES = 5
OTP_MAX_ATTEMPTS = 3

SESSION_PENDING = "otp_pending"
SESSION_CLIENT = "verified_client_id"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?\d{7,15}$")


def normalize_contact(value):
    """Return (kind, contact) where kind is "email" or "phone", or (None, None) if invalid."""
    value = (value or "").strip()
    if EMAIL_RE.match(value):
        return "email", value.lower()
    phone = re.sub(r"[\s\-()]", "", value)
    if PHONE_RE.match(phone):
        return "phone", phone
    return None, None


def _hash(code, contact):
    return salted_hmac("cine-otp", f"{contact}:{code}").hexdigest()


def send_otp(request, raw_contact):
    """Create a new code and send it. Returns a dict:
        {"ok": bool, "error": str|None, "kind": "email"/"phone", "contact": str, "demo_code": str|None}
    """
    kind, contact = normalize_contact(raw_contact)
    if kind is None:
        return {"ok": False, "error": "otp_invalid_contact"}

    code = f"{secrets.randbelow(1_000_000):06d}"
    request.session[SESSION_PENDING] = {
        "contact": contact,
        "kind": kind,
        "hash": _hash(code, contact),
        "expires": (timezone.now() + timedelta(minutes=OTP_VALID_MINUTES)).isoformat(),
        "attempts": 0,
    }

    lang = get_lang(request)
    demo_code = None
    if kind == "email":
        html = render_to_string("emails/otp.html", {"code": code, "lang": lang,
                                                   "dir": "rtl" if lang == "ar" else "ltr",
                                                   "minutes": OTP_VALID_MINUTES})
        subject = translate("otp_email_subject", lang)
        sent = send_email(contact, subject, html, text=f"{subject}: {code}")
        if not sent:
            return {"ok": False, "error": "otp_send_failed"}
    else:
        # SMS is not connected in the demo (no free SMS service). The code is shown on screen instead.
        if getattr(settings, "SMS_DEMO_MODE", True):
            demo_code = code
        else:
            return {"ok": False, "error": "otp_sms_unavailable"}

    return {"ok": True, "error": None, "kind": kind, "contact": contact, "demo_code": demo_code}


def pending_otp(request):
    return request.session.get(SESSION_PENDING)


def cancel_otp(request):
    request.session.pop(SESSION_PENDING, None)


def verify_otp(request, code):
    """Check the code. Returns (client, error). error is None on success, otherwise
    "otp_none", "otp_expired", "otp_wrong" or "otp_too_many"."""
    pending = request.session.get(SESSION_PENDING)
    if not pending:
        return None, "otp_none"

    if timezone.now() > datetime.fromisoformat(pending["expires"]):
        cancel_otp(request)
        return None, "otp_expired"

    code = (code or "").strip()
    if not constant_time_compare(_hash(code, pending["contact"]), pending["hash"]):
        pending["attempts"] += 1
        if pending["attempts"] >= OTP_MAX_ATTEMPTS:
            cancel_otp(request)
            return None, "otp_too_many"
        request.session[SESSION_PENDING] = pending
        return None, "otp_wrong"

    # Verified: find or create the client record for this phone/email
    client, _ = Client.objects.get_or_create(phone_or_email=pending["contact"])
    lang = get_lang(request)
    if client.language != lang:
        client.language = lang
        client.save(update_fields=["language"])
    cancel_otp(request)
    request.session[SESSION_CLIENT] = client.id
    request._verified_client = client
    return client, None


def get_verified_client(request):
    """The client verified in this visit, or None."""
    if hasattr(request, "_verified_client"):
        return request._verified_client
    client = None
    client_id = request.session.get(SESSION_CLIENT)
    if client_id:
        client = Client.objects.filter(id=client_id).first()
    request._verified_client = client
    return client


def attempts_left(request):
    pending = request.session.get(SESSION_PENDING)
    if not pending:
        return OTP_MAX_ATTEMPTS
    return OTP_MAX_ATTEMPTS - pending["attempts"]


def otp_required(view):
    """Decorator: the client must be OTP-verified in this visit before using the view."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if get_verified_client(request) is None:
            return redirect(f"{reverse('verify')}?next={quote(request.get_full_path())}")
        return view(request, *args, **kwargs)
    return wrapper
