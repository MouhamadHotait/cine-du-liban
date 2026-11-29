"""
Login & Session + Role Checking (Phase III, Table 5.2).

Requirements covered:
  FRA1 / FRS1  username + password login for the administrator and staff
  NFR7         lock an account for 15 minutes after 5 failed attempts
  NFR8         each portal only shows what the logged-in role may use
  NFR9         no self-registration: accounts are created by the administrator
  FRA17        administrator session ends after 30 minutes without activity
  FRS4         logging out closes an open timesheet entry (check-out)

How teammates use it in their views:

    from core.auth import admin_required, staff_required

    @admin_required
    def films(request):
        ...                      # request.staff is the logged-in administrator

    @staff_required("CASHIER")
    def cash_collection(request):
        ...                      # only cashiers can open this page
"""
from datetime import datetime, timedelta
from functools import wraps
from urllib.parse import quote

from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import add_never_cache_headers

from .models import Staff, TimesheetEntry

MAX_FAILED_ATTEMPTS = 5
LOCK_MINUTES = 15
ADMIN_IDLE_MINUTES = 30

STAFF_ROLES = ("CASHIER", "CHECKER", "PROJECTIONIST", "CLEANER")

SESSION_STAFF_ID = "staff_id"
SESSION_LAST_ACTIVITY = "staff_last_activity"


# ---------- Login / logout ----------

def authenticate(username, password):
    """Check a username and password. Returns (staff, error).

    error is None on success, otherwise "invalid", "locked" or "inactive".
    """
    try:
        staff = Staff.objects.get(username=username)
    except Staff.DoesNotExist:
        return None, "invalid"

    now = timezone.now()
    if staff.locked_until:
        if staff.locked_until > now:
            return None, "locked"
        staff.locked_until = None  # lock has expired
        staff.failed_attempts = 0

    if not check_password(password, staff.password):
        staff.failed_attempts += 1
        if staff.failed_attempts >= MAX_FAILED_ATTEMPTS:
            staff.locked_until = now + timedelta(minutes=LOCK_MINUTES)
            staff.failed_attempts = 0
            staff.save(update_fields=["failed_attempts", "locked_until"])
            return None, "locked"
        staff.save(update_fields=["failed_attempts", "locked_until"])
        return None, "invalid"

    if not staff.active:
        return None, "inactive"

    staff.failed_attempts = 0
    staff.locked_until = None
    staff.save(update_fields=["failed_attempts", "locked_until"])
    return staff, None


def login_staff(request, staff):
    request.session.cycle_key()  # new session id after login
    request.session[SESSION_STAFF_ID] = staff.id
    request.session[SESSION_LAST_ACTIVITY] = timezone.now().isoformat()
    request.session["portal_entry"] = True  # first portal page sets the Back-button guard


def logout_staff(request):
    staff = current_staff(request, touch=False)
    if staff is not None:
        # FRS4: logging out checks a checked-in staff member out
        open_entry = TimesheetEntry.objects.filter(staff=staff, check_out_time__isnull=True).first()
        if open_entry:
            open_entry.check_out_time = timezone.now()
            open_entry.save(update_fields=["check_out_time"])
    request.session.pop(SESSION_STAFF_ID, None)
    request.session.pop(SESSION_LAST_ACTIVITY, None)


def portal_home_url(staff):
    if staff.role == "ADMIN":
        return reverse("adminportal:dashboard")
    return reverse("staff:dashboard")


# ---------- Who is logged in ----------

def current_staff(request, touch=True):
    """Return the logged-in Staff, or None. Also applies the admin idle timeout."""
    if hasattr(request, "_current_staff"):
        return request._current_staff

    staff = None
    staff_id = request.session.get(SESSION_STAFF_ID)
    if staff_id:
        staff = Staff.objects.filter(id=staff_id, active=True).first()

    if staff is not None and staff.role == "ADMIN":
        last = request.session.get(SESSION_LAST_ACTIVITY)
        if last:
            idle = timezone.now() - datetime.fromisoformat(last)
            if idle > timedelta(minutes=ADMIN_IDLE_MINUTES):
                request.session.pop(SESSION_STAFF_ID, None)
                request.session.pop(SESSION_LAST_ACTIVITY, None)
                request.session["session_expired"] = True
                staff = None

    if staff is not None and touch:
        request.session[SESSION_LAST_ACTIVITY] = timezone.now().isoformat()

    request._current_staff = staff
    return staff


# ---------- Decorators for views ----------

def staff_required(*roles):
    """Allow only logged-in staff. With roles given, only those roles (NFR8)."""
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            staff = current_staff(request)
            if staff is None:
                return redirect(f"{reverse('staff_login')}?next={quote(request.get_full_path())}")
            allowed = roles or STAFF_ROLES
            request.staff = staff
            request.portal_entry = request.session.pop("portal_entry", False)
            if staff.role not in allowed:
                response = render(request, "core/forbidden.html", {"staff": staff}, status=403)
            else:
                response = view(request, *args, **kwargs)
            # Portal pages must never be cached: after logging out, the browser's
            # Back button must not show them again.
            add_never_cache_headers(response)
            return response
        return wrapper
    return decorator


admin_required = staff_required("ADMIN")
