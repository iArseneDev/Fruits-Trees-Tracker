from django.urls import path

from . import views

urlpatterns = [
    path("u/dashboard/", views.user_dashboard, name="user_dashboard"),
    path("u/analytics/", views.user_analytics, name="user_analytics"),

    path("m/dashboard/", views.manage_dashboard, name="manage_dashboard"),
    path("m/analytics/", views.manage_analytics, name="manage_analytics"),

    path("api/public/analytics/", views.api_public_analytics, name="api_public_analytics"),
]