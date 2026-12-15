from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Extra info", {
            "fields": (
                "full_name", "phone", "role", "user_type",
                "province", "district", "sector", "cell", "village",
            )
        }),
    )
    list_display = ("username", "email", "full_name", "role", "user_type")
    list_filter = ("role", "user_type")