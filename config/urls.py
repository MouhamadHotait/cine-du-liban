from django.contrib import admin
from django.urls import path

from core import views as core_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", core_views.home, name="home"),
    path("lang/<str:code>/", core_views.set_language, name="set_language"),
]