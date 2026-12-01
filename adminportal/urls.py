from django.urls import path

from . import views

app_name = "adminportal"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("films/", views.films, name="films"),
    path("films/new/", views.film_edit, name="film_new"),
    path("films/<int:film_id>/edit/", views.film_edit, name="film_edit"),
    path("films/<int:film_id>/delete/", views.film_delete, name="film_delete"),
    path("schedule/", views.schedule, name="schedule"),
    path("schedule/<int:showing_id>/cancel/", views.showing_cancel, name="showing_cancel"),
    path("prices/", views.prices, name="prices"),
    path("polls/", views.polls, name="polls"),
    path("polls/new/", views.poll_new, name="poll_new"),
    path("polls/<int:poll_id>/close/", views.poll_close, name="poll_close"),
        # Private halls (Ibrahim)
    path("private-halls/", views.private_requests, name="private_requests"),
    path("private-halls/<int:reservation_id>/", views.private_request, name="private_request"),
        # Staff (Ibrahim)
    path("staff/", views.staff_list, name="staff"),
    path("staff/new/", views.staff_edit, name="staff_new"),
    path("staff/<int:staff_id>/", views.staff_edit, name="staff_edit"),
    path("staff/<int:staff_id>/shifts/add/", views.shift_add, name="shift_add"),
    path("shifts/<int:shift_id>/delete/", views.shift_delete, name="shift_delete"),
    path("staff/requests/", views.staff_requests, name="staff_requests"),
    path("staff/auto-checkouts/", views.auto_checkouts, name="auto_checkouts"),
    path("reports/", views.reports, name="reports"),
    path("messages/", views.client_messages, name="client_messages"),
    path("messages/<str:kind>/<int:pk>/reply/", views.client_message_reply, name="client_message_reply"),
]