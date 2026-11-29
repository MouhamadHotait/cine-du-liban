"""
Tickets, QR codes and ticket validation (Phase III: Ticket & QR Manager).

Requirements covered:
  FRC10  after payment (or a cash reservation) the client receives a ticket with a unique
         QR code, the film, hall, date, time and seat numbers
  FRS10  the Ticket Checker scans a QR code and sees Valid, Already used, Wrong showing
         or Unpaid; a valid ticket is marked as used

How teammates use it:

    from core.tickets import booking_number, ticket_page_url, qr_svg, validate_ticket
"""
import base64

import segno
from django.core import signing
from django.db import transaction
from django.template.loader import render_to_string
from django.urls import reverse

from .i18n import translate
from .models import Ticket
from .notify import send_email

TICKET_SALT = "cine-ticket"


# ---------- Numbers, links and QR images ----------

def booking_number(booking):
    """Human-readable ticket number, e.g. CDL-000042 (used by the cashier to find a reservation)."""
    return f"CDL-{booking.id:06d}"


def booking_id_from_number(text):
    text = (text or "").strip().upper().replace("CDL-", "").replace("CDL", "")
    return int(text) if text.isdigit() else None


def ticket_token(booking):
    return signing.dumps(booking.id, salt=TICKET_SALT)


def booking_id_from_token(token):
    try:
        return signing.loads(token, salt=TICKET_SALT)
    except signing.BadSignature:
        return None


def ticket_page_url(request, booking):
    return request.build_absolute_uri(reverse("ticket", args=[ticket_token(booking)]))


def qr_svg(code, scale=5):
    """Inline SVG of a QR code, for web pages."""
    return segno.make(code, error="m").svg_inline(scale=scale, dark="#4a1120", light="#ffffff")


def qr_png_base64(code, scale=8):
    """Base64 PNG of a QR code, for email attachments."""
    import io
    buffer = io.BytesIO()
    segno.make(code, error="m").save(buffer, kind="png", scale=scale, border=2)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


# ---------- Sending tickets (FRC10) ----------

def send_tickets_email(request, booking):
    client = booking.client
    if "@" not in client.phone_or_email:
        return False  # SMS is not connected in the demo; the ticket page is shown on screen instead
    lang = client.language
    tickets = list(booking.tickets.select_related("seat").order_by("seat__row", "seat__number"))
    context = {
        "lang": lang,
        "dir": "rtl" if lang == "ar" else "ltr",
        "booking": booking,
        "number": booking_number(booking),
        "film": booking.showing.film,
        "showing": booking.showing,
        "tickets": tickets,
        "url": ticket_page_url(request, booking),
    }
    html = render_to_string("emails/ticket.html", context)
    subject = f"{translate('ticket_email_subject', lang)} – {booking_number(booking)}"
    attachments = [
        {"name": f"ticket-{t.seat.row}{t.seat.number}.png", "content": qr_png_base64(t.qr_code)}
        for t in tickets
    ]
    return send_email(client.phone_or_email, subject, html, attachments=attachments)


# ---------- Ticket Checker (FRS10) ----------

CHECK_RESULTS = {
    "valid": "Valid",
    "used": "Already used",
    "wrong_showing": "Wrong showing",
    "unpaid": "Unpaid",
    "cancelled": "Cancelled",
    "unknown": "Unknown ticket",
}


def validate_ticket(code, showing):
    """Check a scanned QR code against the showing being checked.
    Returns (result, ticket). A valid ticket is marked as used."""
    with transaction.atomic():
        ticket = (Ticket.objects.select_for_update()
                  .select_related("booking__showing__film", "booking__showing__hall", "seat")
                  .filter(qr_code=(code or "").strip()).first())
        if ticket is None:
            return "unknown", None
        booking = ticket.booking
        if booking.status == "CANCELLED":
            return "cancelled", ticket
        if booking.showing_id != showing.id:
            return "wrong_showing", ticket
        if booking.status != "PAID":
            return "unpaid", ticket
        if ticket.used:
            return "used", ticket
        ticket.used = True
        ticket.save(update_fields=["used"])
        return "valid", ticket
