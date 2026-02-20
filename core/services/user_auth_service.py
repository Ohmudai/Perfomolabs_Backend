import bcrypt
import hashlib
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken
from core.models.auth.refresh_token import AuthRefreshToken

from core.models.user.users import User


class UserAuthService:

    @staticmethod
    def user_login(email, password):

        user = User.objects.filter(
            email=email,
            deleted_at__isnull=True
        ).first()

        if not user:
            return None, "Invalid credentials"

        if not user.is_active:
            return None, "Account inactive"

        if user.locked_until and user.locked_until > timezone.now():
            return None, "Account locked"

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            user.password_hash.encode("utf-8")
        ):
            print("DEBUG RAW PASSWORD:", repr(password))
            print("DEBUG HASH:", user.password_hash)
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

        token_hash = hashlib.sha256(str(refresh).encode('utf-8')).hexdigest()
        AuthRefreshToken.objects.create(
            token_hash=token_hash,
            user_type="user",
            user_id=user.user_id,
            expires_at=timezone.now() + timedelta(days=7)
        )

        return {
            "token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user": {
                "id": user.user_id,
                "email": user.email,
                "role": "user"
            }
        }, None
    
    @staticmethod
    def user_refresh_token(refresh_token, request):
        try:
            token_hash = hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()

            stored_token = AuthRefreshToken.objects.filter(
                token_hash=token_hash,
                user_type="user",
                is_revoked=False,
                expires_at__gt=timezone.now()
            ).first()

            if not stored_token:
                # Check if token exists but is revoked or expired for better error message
                expired_token = AuthRefreshToken.objects.filter(
                    token_hash=token_hash,
                    user_type="user"
                ).first()
                
                if expired_token:
                    if expired_token.is_revoked:
                        return None, "Refresh token was revoked"
                    if expired_token.expires_at <= timezone.now():
                        return None, "Refresh token has expired"
                
                return None, "Invalid or expired refresh token"

            stored_token.is_revoked = True
            stored_token.save()

            refresh = RefreshToken()
            refresh["user_id"] = stored_token.user_id

            new_token_hash = hashlib.sha256(str(refresh).encode('utf-8')).hexdigest()
            AuthRefreshToken.objects.create(
                token_hash=new_token_hash,
                user_type="user",
                user_id=stored_token.user_id,
                expires_at=timezone.now() + timedelta(days=7)
            )

            return {"token": str(refresh.access_token)}, None

        except Exception:
            return None, "Refresh token failed"