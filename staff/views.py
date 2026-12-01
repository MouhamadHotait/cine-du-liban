from datetime import date as date_cls
from datetime import timedelta
from urllib.parse import urlencode

from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.auth import logout_staff, staff_required
from core.booking import booking_summary, release_expired
from core.models import Booking, Payment, Showing, StaffRequest
from core.otp import normalize_contact
from core.payments import collect_cash
from core.tickets import CHECK_RESULTS, booking_id_from_number, booking_number, validate_ticket

from . import services


def _auto_checkout_or_none(request):
    """FRS5/FRS6: run automatic check-outs; if this staff member was checked out, end the session."""
    closed = services.run_auto_checkout()
    if request.staff.id in closed:
        logout_staff(request)
        return redirect(reverse("staff_login") + "?auto_checkout=1")
    return None


def _selected_date(request):
    try:
        return date_cls.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        return timezone.localdate()


# ---------- Dashboard, check-in, hours (FRS2, FRS3, FRS7) ----------

@staff_required()
def dashboard(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    return render(request, "staff/dashboard.html", {
        "entry": services.open_entry(request.staff),
        "shifts": services.upcoming_shifts(request.staff),
        "requests": StaffRequest.objects.filter(staff=request.staff).order_by("-start_date")[:5],
        "hours": services.hours_summary(request.staff),
    })


@staff_required()
@require_POST
def check_in(request):
    services.check_in(request.staff)
    return redirect("staff:dashboard")


@staff_required()
def hours(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    return render(request, "staff/hours.html", {
        "hours": services.hours_summary(request.staff),
        "entries": services.recent_entries(request.staff),
    })


# ---------- Requests (FRS8) ----------

@staff_required()
def requests_page(request):
    error = None
    if request.method == "POST":
        kind = request.POST.get("type")
        try:
            start = date_cls.fromisoformat(request.POST.get("start_date", ""))
            end = date_cls.fromisoformat(request.POST.get("end_date") or request.POST.get("start_date", ""))
        except ValueError:
            start = end = None
        if kind not in dict(StaffRequest.TYPES):
            error = "Choose the type of request."
        elif start is None:
            error = "Enter valid dates."
        elif end < start:
            error = "The end date cannot be before the start date."
        elif start < timezone.localdate():
            error = "The dates cannot be in the past."
        else:
            StaffRequest.objects.create(staff=request.staff, type=kind, start_date=start, end_date=end,
                                        reason=request.POST.get("reason", "").strip())
            return redirect(reverse("staff:requests") + "?sent=1")
    return render(request, "staff/requests.html", {
        "types": StaffRequest.TYPES,
        "requests": StaffRequest.objects.filter(staff=request.staff).order_by("-start_date"),
        "error": error,
        "sent": request.GET.get("sent") == "1",
        "today": timezone.localdate(),
    })


# ---------- Cashier (FRS9) ----------

@staff_required("CASHIER")
def cashier(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    checked_in = services.open_entry(request.staff) is not None
    query = request.GET.get("q", "").strip()
    results = []
    if query:
        release_expired()
        booking_id = booking_id_from_number(query)
        _, contact = normalize_contact(query)
        match = Q(client__phone_or_email=contact) if contact else Q(pk__in=[])
        if booking_id:
            match |= Q(id=booking_id)
        bookings = (Booking.objects.filter(match, status__in=["UNPAID", "PAID"],
                                           showing__start_time__gte=timezone.now() - timedelta(hours=3))
                    .select_related("showing__film", "showing__hall", "client").order_by("showing__start_time"))
        for booking in bookings:
            summary = booking_summary(booking)
            results.append({"booking": booking, "number": booking_number(booking),
                            "seats": ", ".join(line["seat"] for line in summary["lines"]),
                            "total": summary["total"]})

    my_payments = (Payment.objects.filter(collected_by=request.staff, time__date=timezone.localdate())
                   .select_related("booking__showing__film").order_by("-time"))
    return render(request, "staff/cashier.html", {
        "checked_in": checked_in, "query": query, "results": results,
        "my_payments": my_payments, "paid": request.GET.get("paid"), "error": request.GET.get("error"),
    })


@staff_required("CASHIER")
@require_POST
def cashier_pay(request, booking_id):
    if services.open_entry(request.staff) is None:
        return redirect(reverse("staff:cashier") + "?error=not_checked_in")
    booking = get_object_or_404(Booking, id=booking_id)
    error = collect_cash(booking, request.staff)
    query = request.POST.get("q", "")
    if error:
        return redirect(f"{reverse('staff:cashier')}?{urlencode({'q': query, 'error': error})}")
    return redirect(f"{reverse('staff:cashier')}?{urlencode({'q': query, 'paid': booking_number(booking)})}")


# ---------- Ticket Checker (FRS10) ----------

def _todays_showings():
    now = timezone.now()
    return (Showing.objects.filter(status="SCHEDULED", start_time__gte=now - timedelta(hours=4),
                                   start_time__lte=now + timedelta(hours=12))
            .select_related("film", "hall").order_by("start_time"))


@staff_required("CHECKER")
def checker(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    showings = list(_todays_showings())
    selected = None
    if request.GET.get("showing"):
        selected = next((s for s in showings if str(s.id) == request.GET["showing"]), None)
    if selected is None and showings:
        # default: the showing that starts soonest from 30 minutes ago onwards
        soon = timezone.now() - timedelta(minutes=30)
        selected = next((s for s in showings if s.start_time >= soon), showings[-1])
    return render(request, "staff/checker.html", {"showings": showings, "selected": selected})


@staff_required("CHECKER")
@require_POST
def checker_validate(request):
    showing = Showing.objects.filter(id=request.POST.get("showing")).first()
    if showing is None:
        return JsonResponse({"result": "error", "label": "Choose a showing first."}, status=400)
    result, ticket = validate_ticket(request.POST.get("code", ""), showing)
    data = {"result": result, "label": CHECK_RESULTS[result]}
    if ticket is not None:
        other = ticket.booking.showing
        data.update({
            "seat": f"{ticket.seat.row}{ticket.seat.number}",
            "film": other.film.title,
            "when": timezone.localtime(other.start_time).strftime("%d/%m %H:%M"),
            "hall": other.hall.name,
            "number": booking_number(ticket.booking),
        })
    return JsonResponse(data)


# ---------- Projectionist and Cleaner (FRS11, FRS12) ----------

@staff_required("PROJECTIONIST")
def projectionist(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    day = _selected_date(request)
    return render(request, "staff/projectionist.html", {"day": day, "schedule": services.day_schedule(day)})


@staff_required("CLEANER")
def cleaner(request):
    stop = _auto_checkout_or_none(request)
    if stop:
        return stop
    day = _selected_date(request)
    return render(request, "staff/cleaner.html", {"day": day, "schedule": services.day_schedule(day)})
