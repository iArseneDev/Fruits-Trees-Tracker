# monitoring/forms.py
from django import forms

from .models import MonitoringRecord, ReplacementRequest


class MonitoringForm(forms.ModelForm):
    class Meta:
        model = MonitoringRecord
        fields = ["status", "harvest_range", "suggestion", "note", "photo"]


class ReplacementForm(forms.ModelForm):
    class Meta:
        model = ReplacementRequest
        fields = ["reason", "replacement_species"]