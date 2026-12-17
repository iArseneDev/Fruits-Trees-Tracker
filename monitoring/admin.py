# monitoring/admin.py
from django.contrib import admin

from .models import MonitoringRecord, ReplacementRequest


@admin.register(MonitoringRecord)
class MonitoringRecordAdmin(admin.ModelAdmin):
    list_display = (
        "id", "tree", "moderator", "status",
        "harvest_range", "observed_at",
    )
    list_filter = ("status", "harvest_range")
    search_fields = ("tree__species__name", "moderator__username")
    autocomplete_fields = ("tree", "moderator")
    readonly_fields = ("observed_at",)


@admin.register(ReplacementRequest)
class ReplacementRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id", "tree", "requested_by", "status",
        "replacement_species", "handled_by", "created_at",
    )
    list_filter = ("status",)
    search_fields = ("tree__species__name", "requested_by__username")
    autocomplete_fields = ("tree", "requested_by", "replacement_species", "handled_by")
    readonly_fields = ("created_at",)