from django.urls import path

from . import views

app_name = "staff"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("check-in/", views.check_in, name="check_in"),
    path("hours/", views.hours, name="hours"),
    path("requests/", views.requests_page, name="requests"),
    path("cashier/", views.cashier, name="cashier"),
    path("cashier/<int:booking_id>/pay/", views.cashier_pay, name="cashier_pay"),
    path("checker/", views.checker, name="checker"),
    path("checker/validate/", views.checker_validate, name="checker_validate"),
    path("projectionist/", views.projectionist, name="projectionist"),
    path("cleaner/", views.cleaner, name="cleaner"),
]
