import bcrypt
import hashlib
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from rest_framework import status
from core.models.admin.admin_users import AdminUser
from core.models.auth.refresh_token import AuthRefreshToken
from core.services.audit_log_service import AuditLogService
from rest_framework.response import Response
from rest_framework import status
from core.models.auth.user_session import UserSession
from django.db.models import Q
MAX_LOGIN_ATTEMPTS = 5
LOCK_TIME_MINUTES = 15


class AuthService:

    @staticmethod
    def admin_login(identifier, password, request=None):
        if "@" in identifier:
            user_filter = Q(email__iexact=identifier)
        elif identifier.isdigit():
            user_filter = Q(phone_number__iexact=identifier)
        else:
            user_filter = Q(username__iexact=identifier)

        admin = AdminUser.objects.filter(
            user_filter,
            deleted_at__isnull=True
        ).first()

        if not admin:
            if request:
                AuditLogService.log_login_attempt(
                    user_type="ADMIN",
                    user_id=None,
                    identifier=identifier,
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
                        identifier=identifier,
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

        # if not bcrypt.checkpw(
        #     password.encode("utf-8"),
        #     admin.password_hash.encode("utf-8")
        # ):
        #     admin.failed_login_attempts += 1

        #     if admin.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
        #         admin.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)

        #     admin.save()
        stored_hash = admin.password_hash.encode("utf-8") if isinstance(admin.password_hash, str) else admin.password_hash
        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            admin.failed_login_attempts += 1

            if admin.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                admin.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)

            admin.save()
            
            if request:
                AuditLogService.log_login_attempt(
                    user_type="ADMIN",
                    user_id=admin.admin_user_id,
                    identifier=identifier,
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
                identifier=identifier,
                request=request,
                success=True
            )

        refresh = RefreshToken()
        refresh["admin_user_id"] = admin.admin_user_id
        refresh["is_super_admin"] = admin.is_super_admin

        access_token = str(refresh.access_token)
        session_token_hash = hashlib.sha256(access_token.encode("utf-8")).hexdigest()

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

        if active_sessions.exists():
            for session in active_sessions:
                session.is_active = False
                session.save()

                if request:
                    AuditLogService.log_session_event(
                        user_id=admin.admin_user_id,
                        event_type="FORCE_LOGOUT",
                        request=request,
                        status="SUCCESS",
                        remarks="Previous session invalidated due to new login"
                    )

        UserSession.objects.create(
            user_id=admin.admin_user_id,
            session_token=session_token_hash,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=timezone.now() + timedelta(hours=8),
            is_active=True
        )

        # ================= SESSION MANAGEMENT END =================

        # Delete old refresh tokens first, then create new
        AuthRefreshToken.objects.filter(
            user_id=admin.admin_user_id,
            user_type="admin"
        ).delete()

        token_hash = hashlib.sha256(str(refresh).encode("utf-8")).hexdigest()

        AuthRefreshToken.objects.create(
            token_hash=token_hash,
            user_type="admin",
            user_id=admin.admin_user_id,
            expires_at=timezone.now() + timedelta(days=7)
        )

        return {
            "token": access_token,
            "refresh_token": str(refresh),
            "user": {
                "id": admin.admin_user_id,
                "email": admin.email,
                "username": str(admin.username) if admin.username else None,
                "role": "SuperAdmin" if admin.is_super_admin else "Admin"
            }
        }, None

    @staticmethod
    def admin_refresh_token(refresh_token, request=None):
        """
        Handle admin token refresh - update UserSession with new token
        Note: Does NOT invalidate other sessions - only updates the current session token
        """
        try:
            refresh = RefreshToken(refresh_token)
            admin_user_id = refresh.get("admin_user_id")

            if not admin_user_id:
                return None, "Invalid refresh token"

            admin = AdminUser.objects.filter(
                admin_user_id=admin_user_id,
                deleted_at__isnull=True
            ).first()

            if not admin:
                return None, "Admin not found"

            # Generate new tokens
            refresh["admin_user_id"] = admin.admin_user_id
            refresh["is_super_admin"] = admin.is_super_admin
            access_token = str(refresh.access_token)
            session_token_hash = hashlib.sha256(access_token.encode("utf-8")).hexdigest()

            # Update UserSession with new token
            ip_address = None
            user_agent = None

            if request:
                ip_address = request.META.get("REMOTE_ADDR")
                user_agent = request.META.get("HTTP_USER_AGENT")

            # Deactivate old sessions and create new one
            UserSession.objects.filter(
                user_id=admin.admin_user_id,
                is_active=True
            ).update(is_active=False)

            UserSession.objects.create(
                user_id=admin.admin_user_id,
                session_token=session_token_hash,
                ip_address=ip_address,
                user_agent=user_agent,
                expires_at=timezone.now() + timedelta(hours=8),
                is_active=True
            )

            return {
                "token": access_token,
                "refresh_token": str(refresh)
            }, None

        except Exception as e:
            return None, str(e)

    @staticmethod
    def get_bearer_token(request):
        auth = request.headers.get("Authorization")

        if not auth or not auth.startswith("Bearer "):
            return None, Response(
                {"status": "error", "message": "Authorization token missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = auth.split(" ")[1]
        return token, None