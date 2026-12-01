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
from core.payments import cash_allowed, reserve_cash, start_card_payment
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
        "cash_allowed": cash_allowed(booking),
    })


@otp_required
@require_POST
def pay(request, token):
    booking = _client_booking(request, token)
    if not hold_is_active(booking):
        return redirect("client:checkout", token=token)
    if request.POST.get("method") == "cash":
        if not reserve_cash(request, booking):
            return redirect("client:checkout", token=token)
        return redirect(reverse("ticket", args=[token]) + "?new=1")
    return start_card_payment(request, booking)
    # ---------- Private hall reservations + chat (FRC17–FRC19) ----------

from datetime import date as date_cls
from datetime import datetime

from core.models import Message, PrivateReservation

from .private_hall import MAX_GUESTS, purge_old_threads


@otp_required
def private_hall(request):
    client = get_verified_client(request)
    lang = get_lang(request)
    errors, data = [], {}

    if request.method == "POST":
        data = {k: request.POST.get(k, "").strip() for k in
                ["date", "start_time", "end_time", "hall_type", "guests", "purpose"]}
        if not all(data.values()):
            errors.append("ph_err_missing")
        else:
            try:
                day = date_cls.fromisoformat(data["date"])
                start = datetime.strptime(data["start_time"], "%H:%M").time()
                end = datetime.strptime(data["end_time"], "%H:%M").time()
                guests = int(data["guests"])
            except ValueError:
                errors.append("ph_err_missing")
            else:
                if day <= timezone.localdate():
                    errors.append("ph_err_date")
                                # An end time earlier than the start time means the event ends after midnight
                start_min = start.hour * 60 + start.minute
                end_min = end.hour * 60 + end.minute
                length = (end_min - start_min) % (24 * 60)
                if not 30 <= length <= 12 * 60:
                    errors.append("ph_err_time")
                if not 1 <= guests <= MAX_GUESTS:
                    errors.append("ph_err_guests")
                if data["hall_type"] not in ("STANDARD", "IMMERSIVE"):
                    errors.append("ph_err_missing")
        if not errors:
            reservation = PrivateReservation.objects.create(
                client=client, date=day, start_time=start, end_time=end,
                hall_type=data["hall_type"], guests=guests, purpose=data["purpose"])
            return redirect(reverse("client:private_thread", args=[reservation.id]) + "?new=1")

    purge_old_threads()
    return render(request, "client/private_hall.html", {
        "errors": [translate(e, lang).replace("{n}", str(MAX_GUESTS)) for e in dict.fromkeys(errors)],
        "data": data,
        "max_guests": MAX_GUESTS,
        "tomorrow": timezone.localdate() + timezone.timedelta(days=1),
        "my_requests": PrivateReservation.objects.filter(client=client).order_by("-date"),
    })


@otp_required
def private_thread(request, reservation_id):
    purge_old_threads()
    reservation = PrivateReservation.objects.filter(id=reservation_id).select_related("client", "hall").first()
    if reservation is None:
        raise Http404
    if reservation.client_id != get_verified_client(request).id:
        return render(request, "client/private_thread.html", {"wrong_contact": True}, status=403)

    cinema_has_written = reservation.messages.filter(sender="ADMIN").exists()
    if request.method == "POST" and cinema_has_written:
        text = request.POST.get("text", "").strip()
        if text:
            Message.objects.create(reservation=reservation, sender="CLIENT", text=text[:2000])
            if reservation.status == "NEW":
                reservation.status = "DISCUSSION"
                reservation.save(update_fields=["status"])
        return redirect("client:private_thread", reservation_id=reservation.id)

    return render(request, "client/private_thread.html", {
        "reservation": reservation,
        "messages_list": reservation.messages.order_by("time"),
        "can_write": cinema_has_written and reservation.status not in ("APPROVED", "REJECTED"),
        "is_new": request.GET.get("new") == "1",
    })
# ---------- Polls: voting (FRC16) ----------

from django.db import transaction

from core.models import Poll, PollOption, Vote

SESSION_PENDING_VOTE = "pending_vote"


def polls_page(request):
    return render(request, "client/polls.html", {"voted": request.GET.get("voted"),
                                                 "already": request.GET.get("already")})


def poll_vote(request, poll_id):
    """POST: remember the choice. If the client isn't verified yet, go through OTP first,
    then come back here (GET) and cast the remembered vote."""
    if request.method == "POST":
        request.session[SESSION_PENDING_VOTE] = {"poll": poll_id, "option": request.POST.get("option")}
        if get_verified_client(request) is None:
            return redirect(f"{reverse('verify')}?next={reverse('client:poll_vote', args=[poll_id])}")

    pending = request.session.pop(SESSION_PENDING_VOTE, None)
    client = get_verified_client(request)
    if not pending or pending["poll"] != poll_id or client is None or not str(pending.get("option", "")).isdigit():
        return redirect("client:polls")

    with transaction.atomic():
        poll = Poll.objects.select_for_update().filter(id=poll_id, status="OPEN").first()
        option = PollOption.objects.filter(id=pending["option"], poll_id=poll_id).first()
        if poll is None or option is None:
            return redirect("client:polls")
        if Vote.objects.filter(client=client, option__poll=poll).exists():
            return redirect(reverse("client:polls") + "?already=1")
        Vote.objects.create(option=option, client=client)
    return redirect(reverse("client:polls") + "?voted=1")
# ---------- Film page (#62) – Reina ----------

from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone

from core.models import Film, Showing

SHOWTIME_DAYS = 7


def film_detail(request, film_id):
    film = get_object_or_404(Film, pk=film_id)
    now = timezone.now()
    today = timezone.localdate()
    showings = (Showing.objects
                .filter(film=film, status="SCHEDULED", start_time__gt=now,
                        start_time__lt=now + timedelta(days=SHOWTIME_DAYS))
                .select_related("hall").order_by("start_time"))

    days = []
    for s in showings:
        day = timezone.localtime(s.start_time).date()
        if not days or days[-1]["date"] != day:
            if day == today:
                key = "film_today"
            elif day == today + timedelta(days=1):
                key = "film_tomorrow"
            else:
                key = f"day_{day.weekday()}"
            days.append({"date": day, "key": key, "showings": []})
        days[-1]["showings"].append(s)

    return render(request, "client/film_detail.html", {"film": film, "days": days, **film_reviews(film)})

    # ---------- Feedback, recommendations and My Replies (#65) – Reina ----------

from django.db.models import Avg
from django.shortcuts import redirect
from django.urls import reverse

from core.models import Feedback, Recommendation
from core.otp import get_verified_client, otp_required

MAX_TEXT = 1000


def _text_field(model):
    """Name of the column holding the client's text (the two tables may name it differently)."""
    names = [f.name for f in model._meta.fields]
    for name in ("comment", "text", "suggestion", "message", "content"):
        if name in names:
            return name


def _public_value():
    try:
        choices = Feedback._meta.get_field("reply_visibility").choices or []
    except Exception:
        choices = []
    for value, _ in choices:
        if "PUB" in str(value).upper():
            return value
    return "PUBLIC"


@otp_required
def feedback(request):
    client = get_verified_client(request)
    films = Film.objects.filter(status="NOW").order_by("title")
    error = None
    if request.method == "POST":
        kind = request.POST.get("kind")
        text = request.POST.get("text", "").strip()[:MAX_TEXT]
        if not text:
            error = "fb_error_text"
        elif kind == "review":
            try:
                rating = int(request.POST.get("rating", ""))
            except ValueError:
                rating = 0
            film_id = request.POST.get("film", "")
            film = films.filter(pk=film_id).first() if film_id.isdigit() else None
            if not 1 <= rating <= 5:
                error = "fb_error_rating"
            else:
                Feedback.objects.create(client=client, film=film, rating=rating,
                                        **{_text_field(Feedback): text})
                return redirect(f"{reverse('client:feedback')}?sent=review")
        elif kind == "recommendation":
            Recommendation.objects.create(client=client, **{_text_field(Recommendation): text})
            return redirect(f"{reverse('client:feedback')}?sent=recommendation")
    return render(request, "client/feedback.html", {
        "films": films, "error": error, "sent": request.GET.get("sent"),
        "selected_film": request.POST.get("film") or request.GET.get("film", ""),
        "max_text": MAX_TEXT,
    })


@otp_required
def my_replies(request):
    client = get_verified_client(request)
    public = _public_value()
    items = []
    for kind, model in (("review", Feedback), ("recommendation", Recommendation)):
        text_field = _text_field(model)
        for obj in model.objects.filter(client=client).order_by("-id"):
            items.append({
                "id": obj.id, "kind": kind,
                "film": getattr(obj, "film", None),
                "rating": getattr(obj, "rating", None),
                "text": getattr(obj, text_field, ""),
                "reply": (getattr(obj, "reply", "") or "").strip(),
                "public": getattr(obj, "reply_visibility", None) == public,
            })
    items.sort(key=lambda i: i["id"], reverse=True)
    return render(request, "client/my_replies.html", {"items": items})


def film_reviews(film):
    reviews = Feedback.objects.filter(film=film).order_by("-id")
    return {
        "reviews": reviews[:10],
        "review_count": reviews.count(),
        "average_rating": reviews.aggregate(a=Avg("rating"))["a"],
        "public_value": _public_value(),
        "review_text_field": _text_field(Feedback),
    }