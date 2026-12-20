# requests_app/forms.py
from django import forms

from .models import SupportRequest

from core.constants import REQ_CHOICES

class SupportRequestForm(forms.ModelForm):
    class Meta:
        model = SupportRequest
        fields = ["subject", "message"]
        widgets = {
            "subject": forms.TextInput(attrs={"maxlength": 150}),
            "message": forms.Textarea(attrs={"rows": 5}),
        }
class AnswerForm(forms.Form):
    answer = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5}),
        label="Your answer",
    )
    status = forms.ChoiceField(choices=REQ_CHOICES, initial="answered")