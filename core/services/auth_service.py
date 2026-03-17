import bcrypt
import hashlib
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.admin.admin_users import AdminUser
from core.models.auth.refresh_token import AuthRefreshToken
from core.services.audit_log_service import AuditLogService
from core.models.auth.user_session import UserSession

MAX_LOGIN_ATTEMPTS = 5
LOCK_TIME_MINUTES = 15


class AuthService:

    @staticmethod
    def admin_login(email, password, request=None):

        admin = AdminUser.objects.filter(
            email=email,
            deleted_at__isnull=True
        ).first()

        if not admin:
            if request:
                AuditLogService.log_login_attempt(
                    user_type="ADMIN",
                    user_id=None,
                    email=email,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )
            return None, "Invalid credentials"

        if admin.locked_until:
            if admin.locked_until > timezone.now():
                if request:
                    AuditLogService.log_login_attempt(
                        user_type="ADMIN",
                        user_id=admin.admin_user_id,
                        email=email,
                        request=request,
                        success=False,
                        failure_reason="Rate limited"
                    )
                return None, {
                    "code": "RATE_LIMITED",
                    "message": f"Too many failed login attempts. Try again after {LOCK_TIME_MINUTES} minutes."
                }
            else:
                admin.locked_until = None
                admin.failed_login_attempts = 0
                admin.save()

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            admin.password_hash.encode("utf-8")
        ):
            admin.failed_login_attempts += 1

            if admin.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                admin.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)

            admin.save()

            if request:
                AuditLogService.log_login_attempt(
                    user_type="ADMIN",
                    user_id=admin.admin_user_id,
                    email=email,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )

            return None, "Invalid credentials"

        admin.failed_login_attempts = 0
        admin.locked_until = None
        admin.last_login = timezone.now()
        admin.save()

        if request:
            AuditLogService.log_login_attempt(
                user_type="ADMIN",
                user_id=admin.admin_user_id,
                email=email,
                request=request,
                success=True
            )

        refresh = RefreshToken()
        refresh["admin_user_id"] = admin.admin_user_id
        refresh["is_super_admin"] = admin.is_super_admin

        # ================= SESSION MANAGEMENT START =================

        ip_address = None
        user_agent = None

        if request:
            ip_address = request.META.get("REMOTE_ADDR")
            user_agent = request.META.get("HTTP_USER_AGENT")

        active_sessions = UserSession.objects.filter(
            user_id=admin.admin_user_id,
            is_active=True,
            expires_at__gt=timezone.now()
        )

        for session in active_sessions:
            session.is_active = False
            session.save()

            if request:
                AuditLogService.log_login_attempt(
                    user_type="ADMIN",
                    user_id=admin.admin_user_id,
                    email=email,
                    request=request,
                    success=True,
                    failure_reason="FORCE_LOGOUT"
                )

        UserSession.objects.create(
            user_id=admin.admin_user_id,
            session_token=str(refresh.access_token),
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=timezone.now() + timedelta(hours=8),
            is_active=True
        )

        # ================= SESSION MANAGEMENT END =================

        token_hash = hashlib.sha256(str(refresh).encode("utf-8")).hexdigest()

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