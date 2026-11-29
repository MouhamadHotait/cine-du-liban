"""
Seat Booking + Pricing (Phase III, Table 5.2).

Requirements covered:
  FRC4  seat map of a showing with seat types, prices and taken seats
  FRC5  selected seats are held for 10 minutes while the client pays
  FRC6  a seat can never be held or sold twice for the same showing (NFR3)
  FRC9  unpaid cash reservations are cancelled 20 minutes before the showtime
  FRA5  ticket price depends on hall type + seat type (Price table)

There is no background job (Vercel has none): expired holds and late cash
reservations are released every time seats are looked at.

How teammates use it:

    from core.booking import seat_map, hold_seats, booking_summary

    rows = seat_map(showing)                      # for the seat map template
    booking, error = hold_seats(client, showing, [12, 13])
    summary = booking_summary(booking)            # lines + total for the payment page
"""
import secrets
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import Booking, Price, Seat, Showing, Ticket

HOLD_MINUTES = 10
CASH_CUTOFF_MINUTES = 20
MAX_SEATS_PER_BOOKING = 10

ACTIVE_STATUSES = ("HELD", "UNPAID", "PAID")  # bookings that occupy their seats


# ---------- Releasing expired holds (FRC5, FRC9) ----------

def release_expired(showing=None):
    """Cancel holds older than 10 minutes and cash reservations too close to the showtime."""
    now = timezone.now()
    holds = Booking.objects.filter(status="HELD", created_time__lt=now - timedelta(minutes=HOLD_MINUTES))
    cash = Booking.objects.filter(status="UNPAID",
                                  showing__start_time__lte=now + timedelta(minutes=CASH_CUTOFF_MINUTES))
    if showing is not None:
        holds = holds.filter(showing=showing)
        cash = cash.filter(showing=showing)
    holds.update(status="CANCELLED")
    cash.update(status="CANCELLED")


def taken_seat_ids(showing):
    release_expired(showing)
    return set(Ticket.objects.filter(booking__showing=showing, booking__status__in=ACTIVE_STATUSES)
               .values_list("seat_id", flat=True))


# ---------- Pricing (FRA5) ----------

def price_table():
    """{(hall_type, seat_type): Decimal} for all prices."""
    return {(p.hall_type, p.seat_type): p.amount for p in Price.objects.all()}


def seat_price(hall, seat, prices=None):
    prices = prices if prices is not None else price_table()
    return prices.get((hall.hall_type, seat.seat_type))


# ---------- Seat map (FRC4) ----------

def seat_map(showing):
    """Rows for the seat map template:
        [{"row": "A", "seats": [{"id", "label", "number", "type", "price", "taken"}, ...]}, ...]
    """
    taken = taken_seat_ids(showing)
    prices = price_table()
    rows = {}
    for seat in Seat.objects.filter(hall=showing.hall).order_by("row", "number"):
        rows.setdefault(seat.row, []).append({
            "id": seat.id,
            "label": f"{seat.row}{seat.number}",
            "number": seat.number,
            "type": seat.seat_type,
            "price": seat_price(showing.hall, seat, prices),
            "taken": seat.id in taken,
        })
    return [{"row": row, "seats": seats} for row, seats in rows.items()]


# ---------- Holding seats (FRC5, FRC6, NFR3) ----------

HOLD_ERRORS = {
    "no_seats": "Please choose at least one seat.",
    "too_many": f"You can book at most {MAX_SEATS_PER_BOOKING} seats at a time.",
    "showing_unavailable": "This showing is no longer available.",
    "bad_seat": "One of the chosen seats does not exist in this hall.",
    "seat_taken": "Sorry, one or more of your seats were just taken. Please choose again.",
}


def hold_seats(client, showing, seat_ids):
    """Hold the given seats for 10 minutes. Returns (booking, error_code).

    The showing row is locked during the check, so two clients choosing the same
    seat at the same moment cannot both get it (NFR3).
    """
    seat_ids = {int(s) for s in seat_ids}
    if not seat_ids:
        return None, "no_seats"
    if len(seat_ids) > MAX_SEATS_PER_BOOKING:
        return None, "too_many"

    with transaction.atomic():
        showing = Showing.objects.select_for_update().select_related("hall").get(pk=showing.pk)
        if showing.status != "SCHEDULED" or showing.start_time <= timezone.now():
            return None, "showing_unavailable"

        seats = list(Seat.objects.filter(id__in=seat_ids, hall=showing.hall))
        if len(seats) != len(seat_ids):
            return None, "bad_seat"

        # The client keeps only one hold per showing: their previous hold is replaced,
        # so its seats do not count as taken for them.
        previous = Booking.objects.filter(client=client, showing=showing, status="HELD")
        own_seats = set(Ticket.objects.filter(booking__in=previous).values_list("seat_id", flat=True))
        if seat_ids & (taken_seat_ids(showing) - own_seats):
            return None, "seat_taken"
        previous.update(status="CANCELLED")

        booking = Booking.objects.create(client=client, showing=showing, status="HELD")
        Ticket.objects.bulk_create([
            Ticket(booking=booking, seat=seat, qr_code=secrets.token_urlsafe(24)) for seat in seats
        ])
        from .payments import apply_loyalty  # FRC12: free Standard seat if earned
        apply_loyalty(booking)
    return booking, None


def hold_expires_at(booking):
    return booking.created_time + timedelta(minutes=HOLD_MINUTES)


def hold_is_active(booking):
    return booking.status == "HELD" and timezone.now() < hold_expires_at(booking)


def cancel_hold(booking):
    if booking.status == "HELD":
        booking.status = "CANCELLED"
        booking.save(update_fields=["status"])


# ---------- Totals for the payment page ----------

def booking_summary(booking):
    """{"lines": [{"seat", "type", "price", "free"}], "total": Decimal, "expires_at": datetime}"""
    prices = price_table()
    hall = booking.showing.hall
    lines, total = [], Decimal("0")
    for ticket in booking.tickets.select_related("seat").order_by("seat__row", "seat__number"):
        price = Decimal("0") if ticket.free else seat_price(hall, ticket.seat, prices)
        total += price
        lines.append({"seat": f"{ticket.seat.row}{ticket.seat.number}",
                      "type": ticket.seat.get_seat_type_display(), "price": price, "free": ticket.free})
    return {"lines": lines, "total": total, "expires_at": hold_expires_at(booking)}
