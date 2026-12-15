from django.contrib.auth.models import AbstractUser
from django.db import models

from core.constants import ROLE_CHOICES, ROLE_USER, USER_TYPE_CHOICES


class User(AbstractUser):
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default=ROLE_USER)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, blank=True)

    # location
    province = models.CharField(max_length=60, blank=True)
    district = models.CharField(max_length=60, blank=True)
    sector = models.CharField(max_length=60, blank=True)
    cell = models.CharField(max_length=60, blank=True)
    village = models.CharField(max_length=60, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name or self.username

    # helpful shortcuts for templates
    @property
    def is_admin_role(self):
        return self.role == "admin"

    @property
    def is_moderator_role(self):
        return self.role == "moderator"

    @property
    def is_normal_user(self):
        return self.role == "user"