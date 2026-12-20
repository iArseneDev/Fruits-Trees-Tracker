# requests_app/models.py
from django.conf import settings
from django.db import models

from core.constants import REQ_CHOICES, REQ_OPEN


class SupportRequest(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_requests",
    )
    subject = models.CharField(max_length=150)
    message = models.TextField()

    status = models.CharField(
        max_length=10,
        choices=REQ_CHOICES,
        default=REQ_OPEN,
    )
    answer = models.TextField(blank=True)
    answered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="answered_requests",
    )
    answered_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.subject} ({self.status})"