import bcrypt
import hashlib
from datetime import timedelta

from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.admin.admin_users import AdminUser
from core.models.auth.refresh_token import AuthRefreshToken


class AuthService:

    @staticmethod
    def admin_login(email, password):

        admin = AdminUser.objects.filter(
            email=email,
            deleted_at__isnull=True
        ).first()

        if not admin:
            return None, "Invalid credentials"

        if not admin.is_active:
            return None, "Account is inactive"

        if admin.locked_until and admin.locked_until > timezone.now():
            return None, "Account is temporarily locked"

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            admin.password_hash.encode("utf-8")
        ):
            admin.failed_login_attempts += 1
            if admin.failed_login_attempts >= 5:
                admin.locked_until = timezone.now() + timedelta(minutes=15)
            admin.save()
            return None, "Invalid credentials"

        admin.failed_login_attempts = 0
        admin.locked_until = None
        admin.last_login = timezone.now()
        admin.save()

        refresh = RefreshToken()
        refresh["admin_user_id"] = admin.admin_user_id
        refresh["is_super_admin"] = admin.is_super_admin

        # 🔑 STORE refresh token
        import hashlib
        from core.models.auth.refresh_token import AuthRefreshToken

        token_hash = hashlib.sha256(str(refresh).encode('utf-8')).hexdigest()
        AuthRefreshToken.objects.create(
            token_hash=token_hash,
            user_type="admin",
            user_id=admin.admin_user_id,
            expires_at=timezone.now() + timedelta(days=7)
        )

        return {
            "token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user": {
                "id": admin.admin_user_id,
                "email": admin.email,
                "role": "admin"
            }
        }, None

    @staticmethod
    def admin_refresh_token(refresh_token, request):
        try:
            token_hash = hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()

            stored_token = AuthRefreshToken.objects.filter(
                token_hash=token_hash,
                user_type="admin",
                is_revoked=False,
                expires_at__gt=timezone.now()
            ).first()

            if not stored_token:
                # Check if token exists but is revoked or expired for better error message
                expired_token = AuthRefreshToken.objects.filter(
                    token_hash=token_hash,
                    user_type="admin"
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
            refresh["admin_user_id"] = stored_token.user_id

            new_token_hash = hashlib.sha256(str(refresh).encode('utf-8')).hexdigest()
            AuthRefreshToken.objects.create(
                token_hash=new_token_hash,
                user_type="admin",
                user_id=stored_token.user_id,
                expires_at=timezone.now() + timedelta(days=7)
            )

            return {
                "token": str(refresh.access_token)
            }, None

        except Exception:
            return None, "Refresh token failed"