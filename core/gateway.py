"""
CedarPay Sandbox – a simulated payment gateway for the demo.

Real gateways (Stripe, PayPal) do not accept merchants in Lebanon, so the demo uses this
sandbox. It behaves like the gateway interface in Phase III, Table 6.10:
  in:  amount + order reference
  out: approved / declined + transaction ID
  refunds use the same interface.

Test cards (any future expiry date, any 3-digit CVC):
  4242 4242 4242 4242  -> approved
  4000 0000 0000 0002  -> declined
Card numbers are only checked, never stored (NFR12).
"""
import re
import secrets
from datetime import date

from django.core import signing
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache

DECLINE_CARD = "4000000000000002"


def _luhn_ok(number):
    total, alt = 0, False
    for digit in reversed(number):
        d = int(digit)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def _expiry_ok(text):
    match = re.fullmatch(r"\s*(\d{1,2})\s*/\s*(\d{2})\s*", text or "")
    if not match:
        return False
    month, year = int(match.group(1)), 2000 + int(match.group(2))
    if not 1 <= month <= 12:
        return False
    today = date.today()
    return (year, month) >= (today.year, today.month)


def _back_to_merchant(order, status, transaction=""):
    from .payments import RETURN_SALT
    result = signing.dumps({"booking": order["booking"], "amount": order["amount"],
                            "status": status, "transaction": transaction}, salt=RETURN_SALT)
    return redirect(f"{reverse('payment_return')}?result={result}")


@never_cache
def pay(request):
    from .payments import GATEWAY_SALT
    try:
        order = signing.loads(request.GET.get("order", ""), salt=GATEWAY_SALT, max_age=60 * 15)
    except signing.BadSignature:
        return render(request, "gateway/pay.html", {"invalid": True}, status=400)

    error = None
    if request.method == "POST":
        if request.POST.get("action") == "cancel":
            return _back_to_merchant(order, "cancelled")

        number = re.sub(r"\D", "", request.POST.get("number", ""))
        name = request.POST.get("name", "").strip()
        cvc = request.POST.get("cvc", "").strip()
        if not name:
            error = "Enter the name on the card."
        elif not (13 <= len(number) <= 19 and _luhn_ok(number)):
            error = "The card number is not valid."
        elif not _expiry_ok(request.POST.get("expiry")):
            error = "The expiry date is not valid."
        elif not re.fullmatch(r"\d{3,4}", cvc):
            error = "The security code is not valid."
        elif number == DECLINE_CARD:
            return _back_to_merchant(order, "declined")
        else:
            transaction = "CP-" + secrets.token_hex(6).upper()
            return _back_to_merchant(order, "approved", transaction)

    return render(request, "gateway/pay.html", {
        "order": order,
        "reference": f"CDL-{order['booking']:06d}",
        "error": error,
    })


def refund(transaction_id, amount):
    """Refund a transaction. The sandbox accepts every refund and returns a refund ID."""
    return {"status": "refunded", "transaction": transaction_id, "amount": str(amount),
            "refund_id": "RF-" + secrets.token_hex(6).upper()}
