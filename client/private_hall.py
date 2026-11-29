"""Private hall reservations (FRC17–FRC19): notifications and the two-year deletion rule."""
from datetime import timedelta

from django.db.models import Max
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from core.i18n import translate
from core.models import PrivateReservation
from core.notify import send_email

KEEP_FOR = timedelta(days=730)  # FRC19: threads are kept two years after their last message
MAX_GUESTS = 80


def purge_old_threads():
    cutoff = timezone.now() - KEEP_FOR
    PrivateReservation.objects.annotate(last=Max("messages__time")).filter(last__lt=cutoff).delete()


def notify_new_message(request, reservation):
    """FRC18 – Ibrahim calls this after the administrator sends a message in a thread.
    Only a notification is sent; the message itself is read on the website after OTP."""
    client = reservation.client
    if "@" not in client.phone_or_email:
        return False  # SMS is not connected in the demo
    lang = client.language
    html = render_to_string("emails/private_message.html", {
        "lang": lang, "dir": "rtl" if lang == "ar" else "ltr",
        "url": request.build_absolute_uri(reverse("client:private_thread", args=[reservation.id])),
    })
    return send_email(client.phone_or_email, translate("ph_email_subject", lang), html)