from datetime import date as date_cls
from datetime import datetime

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.auth import admin_required
from core.models import Film, Hall, Showing
from core.payments import cancel_showing

from . import scheduling
from .forms import FilmForm

@admin_required
def dashboard(request):
    return render(request, "adminportal/dashboard.html")


# ---------- Films (FRA2, FRA19) ----------

@admin_required
def films(request):
    return render(request, "adminportal/films.html", {
        "now_showing": Film.objects.filter(status="NOW").order_by("title"),
        "coming_soon": Film.objects.filter(status="SOON").order_by("release_date"),
    })


@admin_required
def film_edit(request, film_id=None):
    film = get_object_or_404(Film, id=film_id) if film_id else None
    form = FilmForm(request.POST or None, instance=film)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, f"“{saved.title}” was saved.")
        return redirect("adminportal:films")
    return render(request, "adminportal/film_form.html", {"form": form, "film": film})


@admin_required
@require_POST
def film_delete(request, film_id):
    film = get_object_or_404(Film, id=film_id)
    if film.showings.exists():
        messages.error(request, f"“{film.title}” has showings, so it can't be removed. "
                                "Mark it as Coming Soon or cancel its showings instead.")
    else:
        film.delete()
        messages.success(request, f"“{film.title}” was removed.")
    return redirect("adminportal:films")
    # ---------- Scheduling (FRA3, FRA4, FRA16) ----------

@admin_required
def schedule(request):
    films = Film.objects.order_by("title")
    halls = Hall.objects.order_by("name")
    film = Film.objects.filter(id=request.GET.get("film")).first()
    hall = Hall.objects.filter(id=request.GET.get("hall")).first()
    try:
        day = date_cls.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = timezone.localdate()

    context = {"films": films, "halls": halls, "film": film, "hall": hall, "day": day}
    if film and hall:
        context["existing"] = scheduling.showings_on(hall, day)
        context["slots"] = scheduling.free_slots(hall, day, film)

    if request.method == "POST" and film and hall:
        try:
            start_time = datetime.strptime(request.POST.get("start", ""), "%H:%M").time()
            start = datetime.combine(day, start_time, tzinfo=timezone.get_current_timezone())
        except ValueError:
            start = None
        if start is None:
            messages.error(request, "Enter a start time.")
        else:
            with transaction.atomic():
                Hall.objects.select_for_update().get(pk=hall.pk)   # one scheduling at a time per hall
                error = scheduling.check_new_showing(hall, film, start)
                if error is None:
                    Showing.objects.create(film=film, hall=hall, start_time=start)
            if error:
                messages.error(request, error)
            else:
                messages.success(request, f"“{film.title}” scheduled in {hall.name} at {start:%H:%M}.")
        return redirect(f"{reverse('adminportal:schedule')}?film={film.id}&hall={hall.id}&date={day}")

    context["upcoming"] = (Showing.objects.filter(start_time__gte=timezone.now(), status="SCHEDULED")
                           .select_related("film", "hall").order_by("start_time")[:60])
    return render(request, "adminportal/schedule.html", context)


@admin_required
@require_POST
def showing_cancel(request, showing_id):
    showing = get_object_or_404(Showing, id=showing_id, status="SCHEDULED")
    notified = cancel_showing(request, showing)
    messages.success(request, f"Showing cancelled. {notified} ticket holder(s) were notified; "
                              "card payments were refunded.")
    return redirect("adminportal:schedule")
    # ---------- Ticket prices (FRA5) ----------

from decimal import Decimal, InvalidOperation

from core.models import Price, Seat


@admin_required
def prices(request):
    rows = []
    for hall_type, hall_label in Hall.TYPES:
        for seat_type, seat_label in Seat.TYPES:
            price, _ = Price.objects.get_or_create(hall_type=hall_type, seat_type=seat_type,
                                                   defaults={"amount": Decimal("10")})
            rows.append({"price": price, "hall": hall_label, "seat": seat_label, "error": None,
                         "value": price.amount})

    if request.method == "POST":
        valid = True
        for row in rows:
            raw = request.POST.get(f"price_{row['price'].id}", "").strip()
            row["value"] = raw
            try:
                amount = Decimal(raw)
                if amount <= 0 or amount != amount.quantize(Decimal("0.01")):
                    raise InvalidOperation
                row["amount"] = amount
            except (InvalidOperation, ValueError):
                row["error"] = "Enter a positive amount, e.g. 12 or 12.50"
                valid = False
        if valid:
            for row in rows:
                row["price"].amount = row["amount"]
                row["price"].save(update_fields=["amount"])
            messages.success(request, "Prices saved. Tickets already sold keep the price they were paid.")
            return redirect("adminportal:prices")
        messages.error(request, "Some prices are not valid. Nothing was saved.")

    return render(request, "adminportal/prices.html", {"rows": rows})
    # ---------- Polls (FRA13) ----------

from django.db.models import Count

from core.models import Poll, PollOption

from .forms import PollForm


@admin_required
def polls(request):
    rows = []
    for poll in Poll.objects.order_by("-id"):
        options = (poll.options.select_related("film").annotate(count=Count("votes"))
                   .order_by("-count", "film__title"))
        total = sum(o.count for o in options)
        rows.append({"poll": poll, "options": options, "total": total})
    return render(request, "adminportal/polls.html", {"rows": rows})


@admin_required
def poll_new(request):
    form = PollForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            poll = form.save()  # saved as Open = published on the Client Portal
            for film in form.cleaned_data["films"]:
                PollOption.objects.create(poll=poll, film=film)
        messages.success(request, "The poll is published on the cinema website.")
        return redirect("adminportal:polls")
    return render(request, "adminportal/poll_form.html", {"form": form})


@admin_required
@require_POST
def poll_close(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    poll.status = "CLOSED"
    poll.save(update_fields=["status"])
    messages.success(request, "The poll is closed. Clients can no longer vote.")
    return redirect("adminportal:polls")
# ---------- Private hall requests + chat (FRA12) – Ibrahim ----------

from datetime import timedelta

from client.private_hall import notify_new_message, purge_old_threads
from core.models import Message, PrivateReservation


def _private_hall_clash(reservation, hall):
    """Return a description of what already uses the hall during the event, or None."""
    tz = timezone.get_current_timezone()
    start = datetime.combine(reservation.date, reservation.start_time, tzinfo=tz)
    end = datetime.combine(reservation.date, reservation.end_time, tzinfo=tz)
    if end <= start:
        end += timedelta(days=1)  # ends after midnight
    for s in Showing.objects.filter(hall=hall, status="SCHEDULED", start_time__lt=end + scheduling.BUFFER,
                                    start_time__gte=start - timedelta(hours=5)).select_related("film"):
        s_end = s.start_time + timedelta(minutes=s.film.duration)
        if s.start_time < end + scheduling.BUFFER and s_end + scheduling.BUFFER > start:
            return f"showing of “{s.film.title}” at {timezone.localtime(s.start_time):%H:%M}"
    for other in PrivateReservation.objects.filter(hall=hall, status="APPROVED",
                                                   date__in=[reservation.date - timedelta(days=1), reservation.date,
                                                             reservation.date + timedelta(days=1)]
                                                   ).exclude(id=reservation.id):
        o_start = datetime.combine(other.date, other.start_time, tzinfo=tz)
        o_end = datetime.combine(other.date, other.end_time, tzinfo=tz)
        if o_end <= o_start:
            o_end += timedelta(days=1)
        if o_start < end and o_end > start:
            return f"another private event {timezone.localtime(o_start):%d/%m %H:%M}–{timezone.localtime(o_end):%H:%M}"
    return None


@admin_required
def private_requests(request):
    purge_old_threads()
    status = request.GET.get("status", "")
    qs = PrivateReservation.objects.select_related("client", "hall").order_by("date", "start_time")
    if status:
        qs = qs.filter(status=status)
    return render(request, "adminportal/private_requests.html", {
        "requests": qs, "status": status, "statuses": PrivateReservation.STATUS,
    })


@admin_required
def private_request(request, reservation_id):
    reservation = get_object_or_404(PrivateReservation.objects.select_related("client", "hall"), id=reservation_id)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "message":
            text = request.POST.get("text", "").strip()
            if text:
                Message.objects.create(reservation=reservation, sender="ADMIN", text=text[:2000])
                if reservation.status == "NEW":
                    reservation.status = "DISCUSSION"
                    reservation.save(update_fields=["status"])
                emailed = notify_new_message(request, reservation)  # FRC18: email notification to the client
                messages.success(request, "Message sent." + (" The client was notified by email." if emailed
                                 else " The client used a phone number, so they will see it on the website."))
        elif action == "approve":
            hall = Hall.objects.filter(id=request.POST.get("hall"), hall_type=reservation.hall_type).first()
            clash = _private_hall_clash(reservation, hall) if hall else None
            if hall is None:
                messages.error(request, "Choose a hall of the requested type before approving.")
            elif clash:
                messages.error(request, f"{hall.name} is not free then: {clash}. Choose another hall.")
            else:
                reservation.hall = hall
                reservation.status = "APPROVED"
                reservation.save(update_fields=["hall", "status"])
                messages.success(request, f"Request approved in {hall.name}.")
        elif action == "reject":
            reservation.status = "REJECTED"
            reservation.save(update_fields=["status"])
            messages.success(request, "Request rejected.")
        return redirect("adminportal:private_request", reservation_id=reservation.id)

    return render(request, "adminportal/private_request.html", {
        "r": reservation,
        "thread": reservation.messages.order_by("time"),
        "halls": Hall.objects.filter(hall_type=reservation.hall_type).order_by("name"),
    })
# ---------- Staff accounts, roles, shifts, who is working (FRA6, FRA7, FRA8) – Ibrahim ----------

from datetime import timedelta

from django.contrib.auth.hashers import make_password

from core.models import Shift, Staff, TimesheetEntry

from .forms import StaffForm


@admin_required
def staff_list(request):
    working = (TimesheetEntry.objects.filter(check_out_time__isnull=True)
               .select_related("staff").order_by("check_in_time"))
    working_ids = {entry.staff_id for entry in working}
    today = timezone.localdate()
    people = []
    for member in Staff.objects.order_by("-active", "role", "name"):
        people.append({
            "staff": member,
            "working": member.id in working_ids,
            "next_shift": Shift.objects.filter(staff=member, date__gte=today).order_by("date", "start_time").first(),
        })
    return render(request, "adminportal/staff_list.html", {"working": working, "people": people})


@admin_required
def staff_edit(request, staff_id=None):
    member = get_object_or_404(Staff, id=staff_id) if staff_id else None
    form = StaffForm(request.POST or None, instance=member)
    if request.method == "POST" and form.is_valid():
        if member and member.id == request.staff.id and not form.cleaned_data["active"]:
            form.add_error("active", "You cannot deactivate your own account.")
        elif member and member.id == request.staff.id and form.cleaned_data["role"] != "ADMIN":
            form.add_error("role", "You cannot remove your own administrator role.")
        else:
            saved = form.save(commit=False)
            if form.cleaned_data.get("new_password"):
                saved.password = make_password(form.cleaned_data["new_password"])
            saved.save()
            messages.success(request, f"{saved.name}'s account was saved.")
            return redirect("adminportal:staff_edit", staff_id=saved.id)

    shifts = []
    if member:
        shifts = Shift.objects.filter(staff=member, date__gte=timezone.localdate() - timedelta(days=1)) \
                              .order_by("date", "start_time")
    return render(request, "adminportal/staff_form.html", {
        "form": form, "member": member, "shifts": shifts, "today": timezone.localdate(),
    })


@admin_required
@require_POST
def shift_add(request, staff_id):
    member = get_object_or_404(Staff, id=staff_id)
    try:
        day = date_cls.fromisoformat(request.POST.get("date", ""))
        start = datetime.strptime(request.POST.get("start", ""), "%H:%M").time()
        end = datetime.strptime(request.POST.get("end", ""), "%H:%M").time()
    except ValueError:
        messages.error(request, "Enter a date, a start time and an end time.")
        return redirect("adminportal:staff_edit", staff_id=member.id)
    if day < timezone.localdate():
        messages.error(request, "A shift cannot be in the past.")
    elif start == end:
        messages.error(request, "The shift's start and end cannot be the same.")
    elif Shift.objects.filter(staff=member, date=day).exists():
        messages.error(request, f"{member.name} already has a shift on that day. Remove it first.")
    else:
        Shift.objects.create(staff=member, date=day, start_time=start, end_time=end)
        messages.success(request, "Shift added. An end time earlier than the start means it ends after midnight.")
    return redirect("adminportal:staff_edit", staff_id=member.id)


@admin_required
@require_POST
def shift_delete(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)
    staff_id = shift.staff_id
    shift.delete()
    messages.success(request, "Shift removed.")
    return redirect("adminportal:staff_edit", staff_id=staff_id)
# ---------- Staff requests (FRA9) and automatic check-outs (FRA10) – Ibrahim ----------

from core.models import StaffRequest


@admin_required
def staff_requests(request):
    if request.method == "POST":
        req = get_object_or_404(StaffRequest, id=request.POST.get("request_id"), status="PENDING")
        decision = request.POST.get("decision")
        if decision in ("APPROVED", "REJECTED"):
            req.status = decision
            req.save(update_fields=["status"])
            messages.success(request, f"{req.staff.name}'s request was {decision.lower()}. "
                                      "They can see the decision in the Staff Portal.")
        return redirect("adminportal:staff_requests")
    return render(request, "adminportal/staff_requests.html", {
        "pending": StaffRequest.objects.filter(status="PENDING").select_related("staff").order_by("start_date"),
        "decided": StaffRequest.objects.exclude(status="PENDING").select_related("staff").order_by("-start_date")[:30],
    })


@admin_required
def auto_checkouts(request):
    if request.method == "POST":
        entry = get_object_or_404(TimesheetEntry, id=request.POST.get("entry_id"), auto_check_out=True)
        try:
            corrected_time = datetime.strptime(request.POST.get("check_out", ""), "%H:%M").time()
        except ValueError:
            messages.error(request, "Enter the correct check-out time.")
            return redirect("adminportal:auto_checkouts")
        local_in = timezone.localtime(entry.check_in_time)
        corrected = datetime.combine(local_in.date(), corrected_time, tzinfo=local_in.tzinfo)
        if corrected <= entry.check_in_time:
            corrected += timedelta(days=1)  # the shift ended after midnight
        if corrected > timezone.now():
            messages.error(request, "The check-out time cannot be in the future.")
        elif corrected - entry.check_in_time > timedelta(hours=16):
            messages.error(request, "That would make the shift longer than 16 hours. Check the time.")
        else:
            entry.check_out_time = corrected
            entry.auto_check_out = False  # reviewed and corrected by the administrator
            entry.save(update_fields=["check_out_time", "auto_check_out"])
            messages.success(request, f"Check-out for {entry.staff.name} corrected to {corrected:%H:%M}.")
        return redirect("adminportal:auto_checkouts")
    return render(request, "adminportal/auto_checkouts.html", {
        "entries": TimesheetEntry.objects.filter(auto_check_out=True).select_related("staff").order_by("-check_in_time"),
    })
# ---------- Reports (FRA14, FRA15) – Ibrahim ----------

from django.db.models import Q, Sum

from core.models import Payment, Seat
from staff.services import shift_bounds


def _report_period(request):
    today = timezone.localdate()
    try:
        start = date_cls.fromisoformat(request.GET.get("from", ""))
    except ValueError:
        start = today.replace(day=1)
    try:
        end = date_cls.fromisoformat(request.GET.get("to", ""))
    except ValueError:
        end = today + timedelta(days=7)
    if end < start:
        start, end = end, start
    tz = timezone.get_current_timezone()
    return start, end, datetime.combine(start, datetime.min.time(), tzinfo=tz), \
        datetime.combine(end + timedelta(days=1), datetime.min.time(), tzinfo=tz)


@admin_required
def reports(request):
    start, end, period_start, period_end = _report_period(request)

    # ----- FRA14: revenue, tickets sold and average occupancy per film -----
    seats_per_hall = dict(Seat.objects.values("hall").annotate(n=Count("id")).values_list("hall", "n"))
    showings = (Showing.objects.filter(start_time__gte=period_start, start_time__lt=period_end, status="SCHEDULED")
                .select_related("film", "hall")
                .annotate(sold=Count("bookings__tickets", filter=Q(bookings__status="PAID"))))
    revenue_by_showing = dict(
        Payment.objects.filter(booking__status="PAID", booking__showing__in=showings)
        .values("booking__showing").annotate(total=Sum("amount")).values_list("booking__showing", "total")
    )

    films = {}
    for s in showings:
        row = films.setdefault(s.film_id, {"film": s.film, "revenue": Decimal("0"), "tickets": 0,
                                           "showings": 0, "occupancy_sum": 0.0})
        row["revenue"] += revenue_by_showing.get(s.id, Decimal("0"))
        row["tickets"] += s.sold
        row["showings"] += 1
        seats = seats_per_hall.get(s.hall_id) or 1
        row["occupancy_sum"] += s.sold / seats
    film_rows = []
    for row in films.values():
        row["occupancy"] = round(100 * row["occupancy_sum"] / row["showings"], 1)
        film_rows.append(row)
    film_rows.sort(key=lambda r: (r["revenue"], r["tickets"]), reverse=True)
    top_revenue = film_rows[0]["revenue"] if film_rows and film_rows[0]["revenue"] else Decimal("1")
    for row in film_rows:
        row["bar"] = int(100 * row["revenue"] / top_revenue)
    totals = {"revenue": sum((r["revenue"] for r in film_rows), Decimal("0")),
              "tickets": sum(r["tickets"] for r in film_rows),
              "showings": sum(r["showings"] for r in film_rows)}

    # ----- FRA15: cash collected by each cashier per shift -----
    cash_rows = {}
    payments = (Payment.objects.filter(method="CASH", time__gte=period_start, time__lt=period_end)
                .select_related("collected_by").order_by("time"))
    for p in payments:
        local = timezone.localtime(p.time)
        shift_label, shift_key = "Outside a shift", (p.collected_by_id, None, local.date())
        for shift in Shift.objects.filter(staff_id=p.collected_by_id,
                                          date__in=[local.date(), local.date() - timedelta(days=1)]):
            s_start, s_end = shift_bounds(shift)
            if s_start - timedelta(hours=2) <= p.time <= s_end + timedelta(hours=1):
                shift_label = f"{timezone.localtime(s_start):%a %d/%m %H:%M}–{timezone.localtime(s_end):%H:%M}"
                shift_key = (p.collected_by_id, shift.id, shift.date)
                break
        row = cash_rows.setdefault(shift_key, {"cashier": p.collected_by, "shift": shift_label,
                                               "date": shift_key[2], "count": 0, "total": Decimal("0")})
        row["count"] += 1
        row["total"] += p.amount
    cash_list = sorted(cash_rows.values(), key=lambda r: (r["date"], r["cashier"].name if r["cashier"] else ""))

    return render(request, "adminportal/reports.html", {
        "start": start, "end": end, "film_rows": film_rows, "totals": totals,
        "cash_rows": cash_list, "cash_total": sum((r["total"] for r in cash_list), Decimal("0")),
    })
# ---------- Client messages: replies to feedback and recommendations (FRA11) – Ibrahim ----------

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from core.models import Feedback, Recommendation
from core.notify import send_email
from django.utils.html import escape

MESSAGE_MODELS = {"feedback": Feedback, "recommendation": Recommendation}


def _pick(obj, *names):
    """Return the first field that exists on obj (the two tables name their text/time fields differently)."""
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    return None


def _visibility_choices(model):
    try:
        return model._meta.get_field("reply_visibility").choices or []
    except Exception:
        return []


def _message_row(kind, obj):
    return {
        "kind": kind, "obj": obj,
        "label": "Review" if kind == "feedback" else "Recommendation",
        "client": obj.client.phone_or_email if getattr(obj, "client_id", None) else "—",
        "film": _pick(obj, "film"),
        "rating": _pick(obj, "rating"),
        "text": _pick(obj, "comment", "text", "suggestion", "message", "content") or "",
        "time": _pick(obj, "created_time", "time", "created_at", "date"),
        "reply": getattr(obj, "reply", "") or "",
        "visibility": getattr(obj, "reply_visibility", ""),
        "choices": _visibility_choices(type(obj)),
        "can_reply": hasattr(obj, "reply"),
    }


@admin_required
def client_messages(request):
    show = request.GET.get("show", "unanswered")
    rows = []
    for kind, model in MESSAGE_MODELS.items():
        qs = model.objects.select_related("client").order_by("-id")
        if kind == "feedback":
            qs = qs.select_related("film")
        rows += [_message_row(kind, obj) for obj in qs]
    unanswered = sum(1 for r in rows if r["can_reply"] and not r["reply"])
    if show == "unanswered":
        rows = [r for r in rows if r["can_reply"] and not r["reply"]]
    rows.sort(key=lambda r: r["obj"].id, reverse=True)
    return render(request, "adminportal/client_messages.html",
                  {"rows": rows, "show": show, "unanswered": unanswered})


@admin_required
@require_POST
def client_message_reply(request, kind, pk):
    model = MESSAGE_MODELS.get(kind)
    if model is None:
        return redirect("adminportal:client_messages")
    obj = get_object_or_404(model, pk=pk)
    reply = request.POST.get("reply", "").strip()
    if not reply:
        messages.error(request, "Write a reply before saving.")
        return redirect(f"{reverse('adminportal:client_messages')}?show=all")
    first_reply = not (obj.reply or "").strip()
    obj.reply = reply[:2000]
    allowed = [value for value, _ in _visibility_choices(model)]
    visibility = request.POST.get("visibility")
    if allowed:
        obj.reply_visibility = visibility if visibility in allowed else allowed[0]
    obj.save()

    contact = obj.client.phone_or_email if getattr(obj, "client_id", None) else ""
    if first_reply and "@" in contact:
        send_email(contact, "Ciné du Liban replied to your message",
                   f"<p>Thank you for your message:</p><blockquote>{escape(_message_row(kind, obj)['text'])}</blockquote>"
                   f"<p><strong>Our reply:</strong> {escape(obj.reply)}</p>",
                   text=f"Our reply: {obj.reply}")
    messages.success(request, "Reply saved." + (" The client was emailed." if first_reply and "@" in contact else ""))
    return redirect(f"{reverse('adminportal:client_messages')}?show={request.POST.get('show', 'unanswered')}")