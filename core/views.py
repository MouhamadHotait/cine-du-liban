from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .i18n import LANGUAGES
from .models import Film


def home(request):
    # Temporary home page; Reina replaces it with the full film pages (FRC1–FRC3).
    return render(request, "core/home.html", {
        "now_showing": Film.objects.filter(status="NOW").order_by("title"),
        "coming_soon": Film.objects.filter(status="SOON").order_by("release_date"),
    })


def set_language(request, code):
    if code in LANGUAGES:
        request.session["lang"] = code
    next_url = request.GET.get("next", "/")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = "/"
    return redirect(next_url)
