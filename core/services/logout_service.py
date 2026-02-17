from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken

from core.models.auth.jwt_blacklist import JWTBlacklist


class LogoutService:

    @staticmethod
    def logout(token):

        try:
            decoded = AccessToken(token)
        except Exception:
            return False, "Invalid token"

        JWTBlacklist.objects.create(
            token=token,
            expires_at=timezone.now() + timedelta(hours=8)
        )
        return True, None