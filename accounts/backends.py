from django.contrib.auth import get_user_model

User = get_user_model()

class EmailAuthBackend:
    """Authenticate using an e-mail address.

    Keeps Django's default User model. Looks up user by email case-insensitively
    and checks the provided password.
    """

    def authenticate(self, request, email=None, username=None, password=None, **kwargs):
        # Django's auth sends `username`; treat it as email for our flow
        email = email or username
        if not email or not password:
            return None
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return None
        if user.check_password(password):
            return user
        return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
