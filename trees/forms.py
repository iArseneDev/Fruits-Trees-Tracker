from django import forms
from django.contrib.auth import get_user_model

from .models import FruitSpecies, Tree

class TreeForm(forms.ModelForm):
    class Meta:
        model = Tree
        fields = [
            "species", "photo", "planted_at",
            "latitude", "longitude",
            "province", "district", "sector", "cell",
        ]
        widgets = {
            # Filled by browser geolocation JS — never typed by hand
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
            "planted_at": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_latitude(self):
        lat = self.cleaned_data.get("latitude")
        if lat is None:
            raise forms.ValidationError("Location is required. Please allow GPS access.")
        if not (-90 <= lat <= 90):
            raise forms.ValidationError("Invalid latitude.")
        return lat

    def clean_longitude(self):
        lng = self.cleaned_data.get("longitude")
        if lng is None:
            raise forms.ValidationError("Location is required. Please allow GPS access.")
        if not (-180 <= lng <= 180):
            raise forms.ValidationError("Invalid longitude.")
        return lng

class ManageTreeForm(TreeForm):
    """Same as TreeForm but with an owner selector — for moderator/admin use."""
    owner = forms.ModelChoiceField(queryset=None, required=True)

    class Meta(TreeForm.Meta):
        fields = ["owner"] + TreeForm.Meta.fields

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        User = get_user_model()
        self.fields["owner"].queryset = (
            User.objects.filter(role="user")
            .order_by("full_name", "username")
        )
        self.fields["owner"].label_from_instance = (
            lambda u: u.full_name or u.username
        )


class SpeciesForm(forms.ModelForm):
    class Meta:
        model = FruitSpecies
        fields = ["name", "description", "icon", "icon_url", "image"]