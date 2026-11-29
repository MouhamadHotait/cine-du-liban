"""Scheduling rules (FRA3, FRA4): free slots and overlap checks with the 20-minute cleaning buffer."""
from datetime import datetime, time, timedelta

from django.utils import timezone

from core.models import Showing

OPENING = time(12, 0)                 # the cinema opens at 12:00 PM
CLOSING_HOUR_NEXT_DAY = time(0, 0)    # and closes at 12:00 AM
BUFFER = timedelta(minutes=20)


def _day_bounds(day):
    tz = timezone.get_current_timezone()
    opens = datetime.combine(day, OPENING, tzinfo=tz)
    closes = datetime.combine(day + timedelta(days=1), CLOSING_HOUR_NEXT_DAY, tzinfo=tz)
    return opens, closes


def showings_on(hall, day, exclude=None):
    """The hall's scheduled showings that day, each with its end time."""
    opens, closes = _day_bounds(day)
    qs = (Showing.objects.filter(hall=hall, status="SCHEDULED",
                                 start_time__gte=opens - timedelta(hours=4), start_time__lt=closes)
          .select_related("film").order_by("start_time"))
    if exclude:
        qs = qs.exclude(id=exclude)
    return [{"showing": s, "start": s.start_time, "end": s.start_time + timedelta(minutes=s.film.duration)}
            for s in qs]


def free_slots(hall, day, film):
    """[(earliest_start, latest_start)] windows where the film fits, buffer included (FRA3)."""
    opens, closes = _day_bounds(day)
    length = timedelta(minutes=film.duration)
    slots, cursor = [], opens
    for item in showings_on(hall, day):
        latest = item["start"] - BUFFER - length
        if latest >= cursor:
            slots.append((cursor, latest))
        cursor = max(cursor, item["end"] + BUFFER)
    if closes - length >= cursor:
        slots.append((cursor, closes - length))
    return slots


def check_new_showing(hall, film, start):
    """Return an error message, or None if the showing can be saved (FRA4)."""
    opens, closes = _day_bounds(timezone.localtime(start).date())
    end = start + timedelta(minutes=film.duration)
    if start <= timezone.now():
        return "The showing must be in the future."
    if start < opens or end > closes:
        return "The showing must start after 12:00 PM and end by 12:00 AM."
    for item in showings_on(hall, timezone.localtime(start).date()):
        if start < item["end"] + BUFFER and end + BUFFER > item["start"]:
            other = item["showing"]
            return (f"This overlaps “{other.film.title}” ({timezone.localtime(item['start']):%H:%M}–"
                    f"{timezone.localtime(item['end']):%H:%M}) or its 20-minute cleaning buffer.")
    return None