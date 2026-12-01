from django.urls import path

from . import views

app_name = "client"

urlpatterns = [
    # Booking (Mohamad Zaiter)
    path("book/<int:showing_id>/", views.seat_select, name="seats"),
    path("book/<int:showing_id>/hold/", views.hold, name="hold"),
    path("checkout/<str:token>/", views.checkout, name="checkout"),
    path("checkout/<str:token>/pay/", views.pay, name="pay"),
    # Private hall (Mohamad Zaiter)
    path("private-hall/", views.private_hall, name="private_hall"),
    path("private-hall/<int:reservation_id>/", views.private_thread, name="private_thread"),
    # Polls (Mohamad Zaiter)
    path("polls/", views.polls_page, name="polls"),
    path("polls/<int:poll_id>/vote/", views.poll_vote, name="poll_vote"),
    path("films/<int:film_id>/", views.film_detail, name="film_detail"),
    path("feedback/", views.feedback, name="feedback"),
    path("my-replies/", views.my_replies, name="my_replies"),
]