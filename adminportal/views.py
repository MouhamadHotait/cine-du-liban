from django.shortcuts import render

from core.auth import admin_required


@admin_required
def dashboard(request):
    return render(request, "adminportal/dashboard.html")
