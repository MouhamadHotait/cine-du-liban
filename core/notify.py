"""
Email service (Phase III: email/SMS service interface).

Sends emails through Brevo's HTTP API. If BREVO_API_KEY is not set (for example a
teammate's codespace), the email is printed in the terminal instead, so everyone
can still test without the key.

Usage:
    from core.notify import send_email
    send_email("client@example.com", "Subject", "<p>HTML body</p>")
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)

BREVO_URL = "https://api.brevo.com/v3/smtp/email"


def send_email(to, subject, html, text=None, attachments=None):
    """Send one email. attachments: [{"name": "file.png", "content": base64 string}].
    Returns True if it was handed to Brevo (or printed in dev)."""
    api_key = getattr(settings, "BREVO_API_KEY", "")
    if not api_key:
        print("\n" + "=" * 70)
        print(f"EMAIL (not sent – BREVO_API_KEY missing)\nTo: {to}\nSubject: {subject}\n")
        print(text or html)
        if attachments:
            print("Attachments:", ", ".join(a["name"] for a in attachments))
        print("=" * 70 + "\n")
        return True

    payload = {
        "sender": {"name": settings.EMAIL_SENDER_NAME, "email": settings.EMAIL_SENDER},
        "to": [{"email": to}],
        "subject": subject,
        "htmlContent": html,
    }
    if text:
        payload["textContent"] = text
    if attachments:
        payload["attachment"] = attachments

    request = urllib.request.Request(
        BREVO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"api-key": api_key, "Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as error:
        logger.error("Brevo rejected the email to %s: %s %s", to, error.code, error.read()[:500])
    except urllib.error.URLError as error:
        logger.error("Could not reach Brevo: %s", error)
    return False
