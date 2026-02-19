import bcrypt
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.user.users import User


class UserAuthService:

    @staticmethod
    def user_login(username, password):

        user = User.objects.filter(
            username=username,
            deleted_at__isnull=True
        ).first()

        if not user:
            return None, "Invalid credentials"

        if not user.is_active:
            return None, "Account inactive"

        if user.locked_until and user.locked_until > timezone.now():
            return None, "Account locked"

        if not bcrypt.checkpw(
            password.encode(),
            user.password_hash.encode()
        ):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = timezone.now() + timedelta(minutes=15)
            user.save()
            return None, "Invalid credentials"

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.save()

        refresh = RefreshToken()
        refresh["user_id"] = user.user_id
        refresh["user_uid"] = str(user.user_uid)
        refresh["username"] = user.username

        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user_uid": str(user.user_uid),
            "username": user.username,
        }, None