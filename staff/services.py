"""
Staff portal logic: timesheet, hours, shifts and the day's schedule.

Requirements covered:
  FRS3  check-in only when the staff member presses Check In
  FRS5  automatic check-out one hour after the shift ends, flagged for the administrator
  FRS7  hours worked per day, week and month
  FRS11 the day's showings per hall (projectionist)
  FRS12 cleaning windows between showings per hall (cleaner)
"""
from datetime import datetime, timedelta

from django.utils import timezone

from core.models import Shift, Showing, TimesheetEntry

AUTO_CHECKOUT_AFTER = timedelta(hours=1)
CLEANING_BUFFER = timedelta(minutes=20)


# ---------- Shifts ----------

def shift_bounds(shift):
    """(start, end) as aware datetimes. A shift ending after midnight ends the next day."""
    tz = timezone.get_current_timezone()
    start = datetime.combine(shift.date, shift.start_time, tzinfo=tz)
    end = datetime.combine(shift.date, shift.end_time, tzinfo=tz)
    if end <= start:
        end += timedelta(days=1)
    return start, end


def upcoming_shifts(staff, days=7):
    today = timezone.localdate()
    shifts = Shift.objects.filter(staff=staff, date__gte=today, date__lte=today + timedelta(days=days))
    return [{"shift": s, "start": shift_bounds(s)[0], "end": shift_bounds(s)[1]}
            for s in shifts.order_by("date", "start_time")]


def _shift_for_entry(entry):
    """The shift that a check-in belongs to (same day, or yesterday's shift past midnight)."""
    day = timezone.localtime(entry.check_in_time).date()
    for shift in Shift.objects.filter(staff=entry.staff, date__in=[day, day - timedelta(days=1)]):
        start, end = shift_bounds(shift)
        if start - timedelta(hours=2) <= entry.check_in_time <= end:
            return shift
    return None


# ---------- Timesheet (FRS3, FRS4, FRS5) ----------

def open_entry(staff):
    return TimesheetEntry.objects.filter(staff=staff, check_out_time__isnull=True).first()


def check_in(staff):
    if open_entry(staff) is None:
        TimesheetEntry.objects.create(staff=staff, check_in_time=timezone.now())


def run_auto_checkout():
    """Close entries still open one hour after their shift ended. Returns the staff ids closed."""
    now = timezone.now()
    closed = []
    for entry in TimesheetEntry.objects.filter(check_out_time__isnull=True).select_related("staff"):
        shift = _shift_for_entry(entry)
        if shift is None:
            continue
        _, end = shift_bounds(shift)
        if now >= end + AUTO_CHECKOUT_AFTER:
            entry.check_out_time = end + AUTO_CHECKOUT_AFTER
            entry.auto_check_out = True  # flagged for administrator review (FRA10)
            entry.save(update_fields=["check_out_time", "auto_check_out"])
            closed.append(entry.staff_id)
    return closed


# ---------- Hours worked (FRS7) ----------

def _overlap(entry, start, end, now):
    a = max(entry.check_in_time, start)
    b = min(entry.check_out_time or now, end)
    return max(b - a, timedelta(0))


def _hours(delta):
    return round(delta.total_seconds() / 3600, 2)


def hours_summary(staff):
    now = timezone.now()
    tz = timezone.get_current_timezone()
    today = timezone.localdate()
    day_start = datetime.combine(today, datetime.min.time(), tzinfo=tz)
    week_start = day_start - timedelta(days=today.weekday())        # Monday
    month_start = day_start.replace(day=1)
    entries = list(TimesheetEntry.objects.filter(staff=staff, check_in_time__gte=month_start - timedelta(days=1)))
    total = {"day": timedelta(0), "week": timedelta(0), "month": timedelta(0)}
    for entry in entries:
        total["day"] += _overlap(entry, day_start, now, now)
        total["week"] += _overlap(entry, week_start, now, now)
        total["month"] += _overlap(entry, month_start, now, now)
    return {key: _hours(value) for key, value in total.items()}


def recent_entries(staff, limit=30):
    now = timezone.now()
    rows = []
    for entry in TimesheetEntry.objects.filter(staff=staff).order_by("-check_in_time")[:limit]:
        rows.append({"entry": entry, "hours": _hours((entry.check_out_time or now) - entry.check_in_time)})
    return rows


# ---------- The day's schedule (FRS11, FRS12) ----------

def day_schedule(date):
    """[{"hall": Hall, "showings": [{"showing", "start", "end"}], "cleaning": [{"start", "end", "next"}]}]"""
    tz = timezone.get_current_timezone()
    day_start = datetime.combine(date, datetime.min.time(), tzinfo=tz)
    showings = (Showing.objects.filter(start_time__gte=day_start, start_time__lt=day_start + timedelta(days=1),
                                       status="SCHEDULED")
                .select_related("film", "hall").order_by("hall__name", "start_time"))
    halls = {}
    for showing in showings:
        end = showing.start_time + timedelta(minutes=showing.film.duration)
        halls.setdefault(showing.hall, []).append({"showing": showing, "start": showing.start_time, "end": end})

    result = []
    for hall, items in halls.items():
        cleaning = []
        for i, item in enumerate(items):
            following = items[i + 1] if i + 1 < len(items) else None
            cleaning.append({
                "after": item["showing"],
                "start": item["end"],
                "end": following["start"] if following else item["end"] + CLEANING_BUFFER,
                "next": following["showing"] if following else None,
            })
        result.append({"hall": hall, "showings": items, "cleaning": cleaning})
    return result
