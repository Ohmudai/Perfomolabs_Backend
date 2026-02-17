import bcrypt
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.admin.admin_users import AdminUser


class AuthService:
    """
    Authentication service for Admin API (JWT-based).
    """

    @staticmethod
    def admin_login(username, password):

        admin = AdminUser.objects.filter(
            username=username,
            deleted_at__isnull=True
        ).first()

        if not admin:
            return None, "Invalid credentials"

        if not admin.is_active:
            return None, "Account is inactive"

        if admin.locked_until and admin.locked_until > timezone.now():
            return None, "Account is temporarily locked"

        # Password validation (bcrypt)
        if not bcrypt.checkpw(
            password.encode("utf-8"),
            admin.password_hash.encode("utf-8")
        ):
            admin.failed_login_attempts += 1

            if admin.failed_login_attempts >= 5:
                admin.locked_until = timezone.now() + timedelta(minutes=15)

            admin.save()
            return None, "Invalid credentials"

        # Successful login
        admin.failed_login_attempts = 0
        admin.locked_until = None
        admin.last_login = timezone.now()
        admin.save()

        # -----------------------------
        # JWT GENERATION (MANUAL CLAIMS)
        # -----------------------------
        refresh = RefreshToken()

        # Custom claims
        refresh["admin_user_id"] = admin.admin_user_id
        refresh["admin_uid"] = str(admin.admin_uid)
        refresh["username"] = admin.username
        refresh["is_super_admin"] = admin.is_super_admin

        access_token = refresh.access_token

        return {
            "access_token": str(access_token),
            "refresh_token": str(refresh),
            "admin_uid": str(admin.admin_uid),
            "username": admin.username,
        }, None