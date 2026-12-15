# accounts/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),

    path("u/settings/", views.user_settings, name="user_settings"),
    path("m/settings/", views.manage_settings, name="manage_settings"),
    path("m/users/", views.manage_users, name="manage_users"),
    path("m/users/<int:pk>/toggle/", views.manage_user_toggle, name="manage_user_toggle"),
]