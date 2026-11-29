from django.urls import path

from . import views

app_name = "adminportal"

# Administration portal pages (Omar, Ibrahim). Add one path per page, e.g.:
#   path("films/", views.films, name="films"),
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]
