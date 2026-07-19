from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("me/", views.me_view, name="me"),
    path("search/", views.search_users_view, name="search_users"),

    path("friends/", views.list_friends_view, name="list_friends"),
    path("friends/requests/", views.list_pending_requests_view, name="list_pending_requests"),
    path("friends/request/", views.send_friend_request_view, name="send_friend_request"),
    path("friends/<int:friendship_id>/accept/", views.accept_friend_request_view, name="accept_friend_request"),
    path("friends/<int:friendship_id>/reject/", views.reject_friend_request_view, name="reject_friend_request"),
]