# accounts/forms.py
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm

from core.constants import USER_TYPE_CHOICES

from .models import User


class SignupForm(UserCreationForm):
    """
    Public signup — creates a normal user (role='user').
    Admins and moderators are created by other admins in the back office.
    """
    full_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    user_type = forms.ChoiceField(choices=USER_TYPE_CHOICES, required=True)

    province = forms.CharField(max_length=60, required=False)
    district = forms.CharField(max_length=60, required=False)
    sector = forms.CharField(max_length=60, required=False)
    cell = forms.CharField(max_length=60, required=False)

    class Meta:
        model = User
        fields = (
            "username", "full_name", "email", "phone", "user_type",
            "province", "district", "sector", "cell",
            "password1", "password2",
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "user"                      # signup can only create normal users
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        username = cleaned.get("username")
        password = cleaned.get("password")
        if username and password:
            user = authenticate(username=username, password=password)
            if user is None:
                raise forms.ValidationError("Invalid username or password.")
            if not user.is_active:
                raise forms.ValidationError("This account is disabled.")
            cleaned["user"] = user
        return cleaned

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "full_name", "phone", "email",
            "province", "district", "sector", "cell", "village",
        ]