"""
Payment, cash reservations, refunds and loyalty (Phase III: Payment Manager, Loyalty).

Requirements covered:
  FRC8   pay by card through the payment gateway, or "Pay cash at the cinema"
  FRC10  tickets are sent after payment or a cash reservation (core/tickets.py)
  FRC11  clients get no cancel/refund option (nothing here is exposed to clients)
  FRC12  each paid ticket counts toward loyalty; at 5, the next Standard seat in a
         Standard hall is free, then the count resets
  FRS9   the cashier marks a cash reservation as paid; cashier, amount and time are recorded
  FRA16  cancelling a showing notifies ticket holders and refunds card payments

The payment gateway is reached only through gateway_charge_url() and gateway_refund()
(Table 6.10: the system sends the amount and order reference; the gateway returns
approval or rejection and a transaction ID).

How teammates use it:

    from core.payments import start_card_payment, reserve_cash, collect_cash, cancel_showing

    return start_card_payment(request, booking)      # Zaiter: "Pay by card" button
    reserve_cash(request, booking)                   # Zaiter: "Pay cash at the cinema"
    collect_cash(booking, request.staff)             # cashier view (Staff portal)
    cancel_showing(request, showing)                 # Omar: cancel a showing (FRA16)
"""
from decimal import Decimal

from django.core import signing
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone

from .booking import booking_summary, hold_is_active, taken_seat_ids
from .i18n import translate
from .models import Booking, Payment, Showing
from .notify import send_email
from .tickets import booking_number, send_tickets_email

LOYALTY_TARGET = 5
GATEWAY_SALT = "cedarpay"
RETURN_SALT = "cedarpay-return"


# ---------- Loyalty (FRC12) ----------

def apply_loyalty(booking):
    """Mark one Standard seat in a Standard hall as free if the client has earned it."""
    client = booking.client
    if client.loyalty_count < LOYALTY_TARGET or booking.showing.hall.hall_type != "STANDARD":
        return False
    ticket = booking.tickets.filter(seat__seat_type="STANDARD", free=False).first()
    if ticket is None:
        return False
    booking.tickets.filter(free=True).update(free=False)
    ticket.free = True
    ticket.save(update_fields=["free"])
    return True


def _count_loyalty(booking):
    client = booking.client
    used_free = booking.tickets.filter(free=True).exists()
    paid = booking.tickets.filter(free=False).count()
    client.loyalty_count = (0 if used_free else client.loyalty_count) + paid
    client.save(update_fields=["loyalty_count"])


# ---------- Card payment through the gateway (FRC8) ----------

def gateway_charge_url(request, booking, amount):
    """URL of the gateway page, carrying the amount and order reference (signed)."""
    order = signing.dumps({"booking": booking.id, "amount": str(amount)}, salt=GATEWAY_SALT)
    return f"{reverse('cedarpay_pay')}?order={order}"


def start_card_payment(request, booking):
    """Send the client to the payment gateway. Returns a redirect response."""
    apply_loyalty(booking)
    total = booking_summary(booking)["total"]
    if total == 0:  # everything is free (loyalty): no card needed
        _mark_paid(booking, Decimal("0"), "CARD", "LOYALTY-FREE")
        send_tickets_email(request, booking)
        return redirect("ticket", token=_done_token(booking))
    return redirect(gateway_charge_url(request, booking, total))


def _done_token(booking):
    from .tickets import ticket_token
    return ticket_token(booking)


def _mark_paid(booking, amount, method, transaction_id="", staff=None):
    Payment.objects.create(booking=booking, amount=amount, method=method,
                           gateway_transaction_id=transaction_id, collected_by=staff)
    booking.status = "PAID"
    booking.save(update_fields=["status"])
    _count_loyalty(booking)


def complete_card_payment(request, signed_result):
    """Called when the gateway sends the client back. Returns (booking, error_code).
    error_code: None, "bad_result", "declined", "expired"."""
    try:
        result = signing.loads(signed_result, salt=RETURN_SALT, max_age=60 * 30)
    except signing.BadSignature:
        return None, "bad_result"

    booking = Booking.objects.filter(id=result["booking"]).select_related("showing__hall", "client").first()
    if booking is None:
        return None, "bad_result"
    if booking.status == "PAID":
        return booking, None  # page refreshed: already done
    if result["status"] != "approved":
        return booking, "declined"

    with transaction.atomic():
        Showing.objects.select_for_update().get(pk=booking.showing_id)
        booking.refresh_from_db()
        if booking.status == "PAID":
            return booking, None  # a parallel request already completed this payment
        if not hold_is_active(booking):
            # Paid too late: the seats may already belong to someone else. Give the money back.
            gateway_refund(result["transaction"], Decimal(result["amount"]))
            if booking.status == "HELD":
                booking.status = "CANCELLED"
                booking.save(update_fields=["status"])
            return booking, "expired"
        _mark_paid(booking, Decimal(result["amount"]), "CARD", result["transaction"])

    send_tickets_email(request, booking)
    return booking, None


def gateway_refund(transaction_id, amount):
    """Refund through the gateway (same interface, Table 6.10). The sandbox always accepts."""
    from .gateway import refund
    return refund(transaction_id, amount)


# ---------- Cash (FRC8, FRS9) ----------

def cash_allowed(booking):
    """Cash reservations close 20 minutes before the showtime (FRC9)."""
    from .booking import CASH_CUTOFF_MINUTES
    from datetime import timedelta
    return booking.showing.start_time - timezone.now() > timedelta(minutes=CASH_CUTOFF_MINUTES)


def reserve_cash(request, booking):
    """'Pay cash at the cinema': the hold becomes an unpaid reservation and the ticket is sent.
    Unpaid reservations are cancelled 20 minutes before the showtime (FRC9, core/booking.py)."""
    if not hold_is_active(booking) or not cash_allowed(booking):
        return False
    apply_loyalty(booking)
    booking.status = "UNPAID"
    booking.save(update_fields=["status"])
    send_tickets_email(request, booking)
    return True


def collect_cash(booking, staff):
    """Cashier marks a cash reservation as paid. Returns error code or None."""
    taken_seat_ids(booking.showing)  # releases late reservations first
    with transaction.atomic():
        booking = Booking.objects.select_for_update().get(pk=booking.pk)  # a double click waits here
        if booking.status == "PAID":
            return "already_paid"
        if booking.status != "UNPAID":
            return "expired"
        total = booking_summary(booking)["total"]
        _mark_paid(booking, total, "CASH", staff=staff)
    return None


# ---------- Cancelling a showing (FRA16) ----------

def cancel_showing(request, showing):
    """Cancel a showing: refund card payments and email every ticket holder."""
    showing.status = "CANCELLED"
    showing.save(update_fields=["status"])
    notified = 0
    bookings = showing.bookings.filter(status__in=["HELD", "UNPAID", "PAID"]).select_related("client")
    for booking in bookings:
        payment = Payment.objects.filter(booking=booking).first()
        if booking.status == "PAID" and payment and payment.method == "CARD" and payment.amount > 0:
            gateway_refund(payment.gateway_transaction_id, payment.amount)
        was_held = booking.status == "HELD"
        booking.status = "CANCELLED"
        booking.save(update_fields=["status"])
        if not was_held and "@" in booking.client.phone_or_email:
            _send_cancellation(booking, payment)
            notified += 1
    return notified


def _send_cancellation(booking, payment):
    lang = booking.client.language
    film = booking.showing.film
    title = getattr(film, {"ar": "title_arabic", "fr": "title_french"}.get(lang, "title"), "") or film.title
    when = timezone.localtime(booking.showing.start_time).strftime("%d/%m/%Y %H:%M")
    refund_note = ""
    if payment and payment.method == "CARD" and payment.amount > 0:
        refund_note = translate("cancel_email_refund_card", lang)
    elif payment and payment.method == "CASH":
        refund_note = translate("cancel_email_refund_cash", lang)
    body = (f"<p>{translate('cancel_email_body', lang)}</p>"
            f"<p><strong>{title}</strong> – {when} – {booking.showing.hall.name}</p>"
            f"<p>{translate('ticket_number', lang)}: {booking_number(booking)}</p>"
            f"<p>{refund_note}</p>")
    html = f'<div dir="{"rtl" if lang == "ar" else "ltr"}" style="font-family:Arial,sans-serif">{body}</div>'
    send_email(booking.client.phone_or_email, translate("cancel_email_subject", lang), html)
