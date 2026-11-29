from django.contrib import admin
from django.urls import include, path

from core import gateway
from core import views as core_views

urlpatterns = [
    # Client portal
    path("", core_views.home, name="home"),
    path("lang/<str:code>/", core_views.set_language, name="set_language"),
    path("verify/", core_views.verify, name="verify"),
    path("payment/return/", core_views.payment_return, name="payment_return"),
    path("payment/retry/<str:token>/", core_views.retry_payment, name="retry_payment"),
    path("ticket/<str:token>/", core_views.ticket, name="ticket"),

    # Simulated payment gateway (stands in for the external gateway of Table 6.10)
    path("cedarpay/pay/", gateway.pay, name="cedarpay_pay"),
    path("", include("client.urls")),

    # Staff / administrator login
    path("login/", core_views.staff_login, name="staff_login"),
    path("logout/", core_views.staff_logout, name="staff_logout"),

    # Administration portal and Staff portal
    path("administration/", include("adminportal.urls")),
    path("staff/", include("staff.urls")),

    # Django's built-in database admin (developer tool only, not part of the system)
    path("django-admin/", admin.site.urls),
]
