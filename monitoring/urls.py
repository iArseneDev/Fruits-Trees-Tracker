# monitoring/urls.py
from django.urls import path

from . import views

urlpatterns = [
    # user
    path("u/monitoring/", views.user_monitoring, name="user_monitoring"),

    # moderator / admin
    path("m/monitoring/", views.moderator_monitoring, name="moderator_monitoring"),
    path("m/replacements/", views.replacement_list, name="replacement_list"),
    path("m/replacements/new/<int:tree_pk>/", views.replacement_new, name="replacement_new"),
    path("m/replacements/direct/<int:tree_pk>/", views.replacement_direct, name="replacement_direct"),

    # JSON APIs
    path("api/nearby-trees/", views.api_nearby_trees, name="api_nearby_trees"),
    path("api/monitoring/add/", views.api_monitoring_add, name="api_monitoring_add"),
]