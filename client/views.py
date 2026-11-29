from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from core.booking import MAX_SEATS_PER_BOOKING, booking_summary, hold_is_active, hold_seats, seat_map
from core.i18n import get_lang, translate
from core.models import Booking, Showing
from core.otp import get_verified_client, otp_required
from core.payments import reserve_cash, start_card_payment
from core.tickets import booking_id_from_token, ticket_token

SESSION_SELECTION = "seat_selection"


def _bookable_showing(showing_id):
    return get_object_or_404(Showing.objects.select_related("film", "hall"),
                             id=showing_id, status="SCHEDULED", start_time__gt=timezone.now())


# ---------- 1. Seat map (FRC4) ----------

@never_cache
def seat_select(request, showing_id):
    showing = _bookable_showing(showing_id)
    error = request.session.pop("booking_error", None)

    if request.method == "POST":
        seat_ids = [s for s in request.POST.get("seats", "").split(",") if s.isdigit()]
        if not seat_ids:
            error = "hold_no_seats"
        else:
            request.session[SESSION_SELECTION] = {"showing": showing.id, "seats": seat_ids}
            return redirect("client:hold", showing_id=showing.id)

    rows = seat_map(showing)
    prices = {}
    for row in rows:
        for seat in row["seats"]:
            prices.setdefault(seat["type"], seat["price"])
    return render(request, "client/seat_map.html", {
        "showing": showing,
        "rows": rows,
        "prices": prices,
        "max_seats": MAX_SEATS_PER_BOOKING,
        "error": translate(error, get_lang(request)) if error else None,
    })


# ---------- 2. OTP, then hold the seats for 10 minutes (FRC5, FRC6, FRC7) ----------

@otp_required
def hold(request, showing_id):
    showing = _bookable_showing(showing_id)
    selection = request.session.get(SESSION_SELECTION)
    if not selection or selection["showing"] != showing.id:
        return redirect("client:seats", showing_id=showing.id)

    booking, error = hold_seats(get_verified_client(request), showing, selection["seats"])
    request.session.pop(SESSION_SELECTION, None)
    if error:
        request.session["booking_error"] = "hold_" + error
        return redirect("client:seats", showing_id=showing.id)
    return redirect("client:checkout", token=ticket_token(booking))


# ---------- 3. Checkout: card or cash (FRC8) ----------

def _client_booking(request, token):
    client = get_verified_client(request)
    booking = (Booking.objects.select_related("showing__film", "showing__hall", "client")
               .filter(id=booking_id_from_token(token)).first())
    if booking is None or client is None or booking.client_id != client.id:
        raise Http404
    return booking


@never_cache
@otp_required
def checkout(request, token):
    booking = _client_booking(request, token)
    if booking.status in ("PAID", "UNPAID"):
        return redirect("ticket", token=token)
    if not hold_is_active(booking):
        return render(request, "client/checkout.html", {"booking": booking, "expired": True})
    summary = booking_summary(booking)
    return render(request, "client/checkout.html", {
        "booking": booking,
        "summary": summary,
        "token": token,
        "seconds_left": max(0, int((summary["expires_at"] - timezone.now()).total_seconds())),
    })


@otp_required
@require_POST
def pay(request, token):
    booking = _client_booking(request, token)
    if not hold_is_active(booking):
        return redirect("client:checkout", token=token)
    if request.POST.get("method") == "cash":
        reserve_cash(request, booking)
        return redirect(reverse("ticket", args=[token]) + "?new=1")
    return start_card_payment(request, booking)