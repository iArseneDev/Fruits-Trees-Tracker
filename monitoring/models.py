# monitoring/models.py
from django.conf import settings
from django.db import models

from core.constants import (
    HEALTH_CHOICES,
    HARVEST_CHOICES,
    HARVEST_NONE,
    REPL_CHOICES,
    REPL_PENDING,
)


class MonitoringRecord(models.Model):
    tree = models.ForeignKey(
        "trees.Tree",
        on_delete=models.CASCADE,
        related_name="monitorings",
    )
    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="monitorings_done",
    )

    status = models.CharField(max_length=10, choices=HEALTH_CHOICES)
    harvest_range = models.CharField(
        max_length=10,
        choices=HARVEST_CHOICES,
        default=HARVEST_NONE,
    )

    suggestion = models.TextField(blank=True)  # what owner should do if sick
    note = models.TextField(blank=True)
    photo = models.ImageField(upload_to="monitoring/", blank=True)

    observed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-observed_at"]

    def __str__(self):
        return f"{self.tree.species.name} — {self.status} ({self.observed_at:%Y-%m-%d})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        tree = self.tree
        tree.health_status = self.status
        tree.is_dead = (self.status == "dead")
        tree.save(update_fields=["health_status", "is_dead", "updated_at"])

class ReplacementRequest(models.Model):
    tree = models.ForeignKey(
        "trees.Tree",
        on_delete=models.CASCADE,
        related_name="replacement_requests",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="replacement_requests",
    )
    status = models.CharField(
        max_length=10,
        choices=REPL_CHOICES,
        default=REPL_PENDING,
    )
    reason = models.TextField(blank=True)
    replacement_species = models.ForeignKey(
        "trees.FruitSpecies",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="replacement_requests",
    )
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="handled_replacements",
    )
    handled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Replacement for tree #{self.tree_id} — {self.status}"