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

from client.private_hall import notify_new_message, purge_old_threads
from core.models import Message, PrivateReservation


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
                notify_new_message(request, reservation)  # FRC18: email notification to the client
                messages.success(request, "Message sent. The client was notified by email.")
        elif action == "approve":
            hall = Hall.objects.filter(id=request.POST.get("hall"), hall_type=reservation.hall_type).first()
            if hall is None:
                messages.error(request, "Choose a hall of the requested type before approving.")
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