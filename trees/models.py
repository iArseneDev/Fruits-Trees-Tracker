# trees/models.py
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from core.constants import (
    HEALTH_CHOICES,
    HEALTH_UNKNOWN,
)
from core.utils import find_conflicting_tree, haversine_m


class FruitSpecies(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=40, default="tree")
    icon_url = models.URLField(blank=True)
    image = models.ImageField(upload_to="species/", blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Fruit species"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Tree(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="trees",
    )
    species = models.ForeignKey(
        FruitSpecies,
        on_delete=models.PROTECT,
    )

    latitude = models.FloatField()
    longitude = models.FloatField()

    photo = models.ImageField(upload_to="trees/", blank=True)
    planted_at = models.DateField(null=True, blank=True)

    health_status = models.CharField(
        max_length=10,
        choices=HEALTH_CHOICES,
        default=HEALTH_UNKNOWN,
    )
    is_dead = models.BooleanField(default=False)

    replaced_by = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="replaces",
    )

    # location hierarchy
    province = models.CharField(max_length=60, blank=True)
    district = models.CharField(max_length=60, blank=True)
    sector = models.CharField(max_length=60, blank=True)
    cell = models.CharField(max_length=60, blank=True)

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_trees",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.species.name} @ {self.latitude:.4f},{self.longitude:.4f}"

    # ------- business rule: 4 meter minimum distance -------
    def clean(self):
        super().clean()
        if self.latitude is None or self.longitude is None:
            return

        conflict = find_conflicting_tree(
            self.latitude,
            self.longitude,
            exclude_tree_id=self.pk,
        )
        if conflict:
            d = haversine_m(
                self.latitude, self.longitude,
                conflict.latitude, conflict.longitude,
            )
            raise ValidationError({
                "latitude": (
                    f"A tree already exists {d:.1f} m away. "
                    f"Trees must be at least 4 m apart."
                )
            })

    def save(self, *args, **kwargs):
        update_fields = kwargs.get("update_fields")
        if update_fields is None or "latitude" in update_fields or "longitude" in update_fields:
            self.clean()
            super().save(*args, **kwargs)

    # ------- convenience properties for templates -------
    @property
    def is_harvesting(self):
        # Set by MonitoringRecord.harvest_range; not stored on Tree.
        # We keep this property for templates that need it.
        latest = self.monitorings.order_by("-observed_at").first()
        if latest and latest.harvest_range and latest.harvest_range != "none":
            return True
        return False