# requests_app/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path("u/help/", views.user_help, name="user_help"),
    path("u/requests/new/", views.user_request_new, name="user_request_new"),

    path("m/requests/", views.manage_requests, name="manage_requests"),
    path("m/requests/<int:pk>/", views.manage_request_detail, name="manage_request_detail"),
]