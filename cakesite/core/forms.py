# core/forms.py
from django import forms
from .models import ContactMessage
import re

RE_LETTERS = re.compile(r"^[A-Za-z ]+$")
RE_DIGITS  = re.compile(r"^[0-9]{10,15}$")

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Name*", "class": "in"}),
            "email": forms.EmailInput(attrs={"placeholder": "E Mail*", "class": "in"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone Number*", "class": "in"}),
            "subject": forms.TextInput(attrs={"placeholder": "Subject*", "class": "in"}),
            "message": forms.Textarea(attrs={"placeholder": "Message*", "class": "in ta", "rows": 4}),
        }

    def clean_name(self):
        v = self.cleaned_data["name"].strip()
        if not RE_LETTERS.match(v):
            raise forms.ValidationError("Only letters and spaces are allowed.")
        return v

    def clean_subject(self):
        v = self.cleaned_data["subject"].strip()
        if not RE_LETTERS.match(v):
            raise forms.ValidationError("Only letters and spaces are allowed.")
        return v

    def clean_phone(self):
        v = self.cleaned_data["phone"].strip()
        if not RE_DIGITS.match(v):
            raise forms.ValidationError("Enter a valid phone number (10–15 digits).")
        return v


# core/forms.py
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="E-Mail",
        widget=forms.EmailInput(attrs={
            "placeholder": "Enter Your E-Mail", "autocomplete": "email"
        })
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "placeholder": "Enter Your Password", "autocomplete": "current-password"
        })
    )

    # let user login using email (map to username)
    def clean(self):
        cleaned = super().clean()
        return cleaned


class RegisterForm(UserCreationForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        "placeholder": "Enter Your E-Mail", "autocomplete": "email"
    }))
    first_name = forms.CharField(required=False, widget=forms.TextInput(attrs={
        "placeholder": "First Name"
    }))
    last_name = forms.CharField(required=False, widget=forms.TextInput(attrs={
        "placeholder": "Last Name"
    }))
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={
        "placeholder": "Enter Your Password", "autocomplete": "new-password"
    }))
    password2 = forms.CharField(label="Confirm Password", widget=forms.PasswordInput(attrs={
        "placeholder": "Re-enter Password", "autocomplete": "new-password"
    }))
    agree = forms.BooleanField(label="I have read and agree to the Terms and Privacy Policy")

    class Meta:
        model = User
        fields = ("email", "password1", "password2", "first_name", "last_name")

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this e‑mail already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        # Use email as username so login is by email
        user.username = self.cleaned_data["email"].lower()
        user.email = self.cleaned_data["email"].lower()
        if commit:
            user.save()
        return user
