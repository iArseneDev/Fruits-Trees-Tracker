# trees/urls.py
from django.urls import path

from . import views

urlpatterns = [
    # user pages
    path("u/trees/", views.user_tree_list, name="user_trees"),
    path("u/trees/add/", views.tree_add, name="tree_add"),
    path("u/trees/<int:pk>/", views.tree_detail, name="tree_detail"),

    # moderator / admin pages
    path("m/trees/", views.manage_trees, name="manage_trees"),
    path("m/trees/add/", views.manage_tree_add, name="manage_tree_add"),
    path("m/trees/<int:pk>/", views.manage_tree_detail, name="manage_tree_detail"),
    path("m/species/", views.species_list, name="species_list"),
    path("m/species/add/", views.species_add, name="species_add"),

    # JSON APIs
    path("api/tree/<int:pk>/", views.api_tree_detail, name="api_tree_detail"),
    path("api/species/", views.api_species, name="api_species"),
    path("api/check-distance/", views.api_check_distance, name="api_check_distance"),
    path("api/public/trees/", views.api_public_trees, name="api_public_trees"),
]