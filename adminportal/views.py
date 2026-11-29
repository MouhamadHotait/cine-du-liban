from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.auth import admin_required
from core.models import Film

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