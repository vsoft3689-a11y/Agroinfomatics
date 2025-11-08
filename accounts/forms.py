from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

User = get_user_model()

class EmailSignUpForm(forms.Form):
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data.get("email").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1")
        p2 = cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Passwords do not match.")
        return cleaned

    def save(self):
        email = self.cleaned_data["email"].lower()
        password = self.cleaned_data["password1"]
        # derive username from email prefix; ensure uniqueness
        base_username = email.split("@")[0][:150] or "user"
        username = base_username
        i = 1
        while User.objects.filter(username=username).exists():
            suffix = f"{i}"
            username = f"{base_username[:150-len(suffix)-1]}_{suffix}"
            i += 1
        user = User.objects.create_user(username=username, email=email, password=password)
        return user

class EmailAuthenticationForm(AuthenticationForm):
    """Override AuthenticationForm to accept email field instead of username."""
    username = forms.EmailField(label="Email")

    def confirm_login_allowed(self, user):
        # Allow default behavior
        return super().confirm_login_allowed(user)
