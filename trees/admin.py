from django.contrib import admin

from .models import FruitSpecies, Tree


@admin.register(FruitSpecies)
class FruitSpeciesAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "created_by", "created_at")
    search_fields = ("name",)


@admin.register(Tree)
class TreeAdmin(admin.ModelAdmin):
    list_display = (
        "id", "species", "owner", "health_status", "is_dead",
        "latitude", "longitude", "district", "created_at",
    )
    list_filter = ("health_status", "is_dead", "species", "district")
    search_fields = ("owner__username", "species__name", "district", "sector")
    autocomplete_fields = ("species", "owner")