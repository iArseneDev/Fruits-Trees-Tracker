# requests_app/admin.py
from django.contrib import admin

from .models import SupportRequest


@admin.register(SupportRequest)
class SupportRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "sender", "subject", "status", "answered_by", "created_at")
    list_filter = ("status",)
    search_fields = ("subject", "sender__username", "message")
    autocomplete_fields = ("sender", "answered_by")
    readonly_fields = ("created_at", "answered_at")