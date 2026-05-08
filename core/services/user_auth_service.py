import bcrypt
import hashlib
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.user.users import User
from core.models.auth.refresh_token import AuthRefreshToken
from core.services.audit_log_service import AuditLogService
from core.models.auth.user_session import UserSession


MAX_LOGIN_ATTEMPTS = 5
LOCK_TIME_MINUTES = 15


class UserAuthService:

    @staticmethod
    def user_login(email, password, request=None):

        user = User.objects.filter(
            email=email,
            deleted_at__isnull=True
        ).first()

        if not user:
            if request:
                AuditLogService.log_login_attempt(
                    user_type="USER",
                    user_id=None,
                    email=email,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )
            return None, "Invalid credentials"

        # HARD LOCK CHECK
        if user.locked_until:
            if user.locked_until > timezone.now():
                if request:
                    AuditLogService.log_login_attempt(
                        user_type="USER",
                        user_id=user.user_id,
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
                user.locked_until = None
                user.failed_login_attempts = 0
                user.save()

        # PASSWORD CHECK
        if not bcrypt.checkpw(
            password.encode("utf-8"),
            user.password_hash.encode("utf-8")
        ):
            user.failed_login_attempts += 1

            if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                user.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)

            user.save()

            if request:
                AuditLogService.log_login_attempt(
                    user_type="USER",
                    user_id=user.user_id,
                    email=email,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )

            return None, "Invalid credentials"

        # SUCCESS LOGIN
        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.save()

        if request:
            AuditLogService.log_login_attempt(
                user_type="USER",
                user_id=user.user_id,
                email=email,
                request=request,
                success=True
            )

        # ================= TOKEN GENERATION =================
        refresh = RefreshToken.for_user(user)
        refresh["user_id"] = user.user_id

        access_token = str(refresh.access_token)
        session_token_hash = hashlib.sha256(access_token.encode("utf-8")).hexdigest()

        # ================= SESSION MANAGEMENT START =================

        ip_address = None
        user_agent = None

        if request:
            ip_address = request.META.get("REMOTE_ADDR")
            user_agent = request.META.get("HTTP_USER_AGENT")

        # IMPORTANT: deactivate ALL previous sessions for this user
        previous_sessions = UserSession.objects.filter(
            user_id=user.user_id,
            is_active=True
        )

        if previous_sessions.exists():
            # Log FORCE_LOGOUT event for each previous session
            for session in previous_sessions:
                if request:
                    AuditLogService.log_session_event(
                        user_id=user.user_id,
                        event_type="FORCE_LOGOUT",
                        request=request,
                        status="SUCCESS",
                        remarks="Previous session invalidated due to new login"
                    )
            previous_sessions.update(is_active=False)

        # create NEW session
        UserSession.objects.create(
            user_id=user.user_id,
            session_token=session_token_hash,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=timezone.now() + timedelta(hours=8),
            is_active=True
        )

        # ================= SESSION MANAGEMENT END =================

        # REFRESH TOKEN STORE - Delete old tokens first, then create new
        AuthRefreshToken.objects.filter(
            user_id=user.user_id,
            user_type="user"
        ).delete()

        token_hash = hashlib.sha256(str(refresh).encode("utf-8")).hexdigest()

        AuthRefreshToken.objects.create(
            token_hash=token_hash,
            user_type="user",
            user_id=user.user_id,
            expires_at=timezone.now() + timedelta(days=7)
        )

        return {
            "token": access_token,
            "refresh_token": str(refresh),
            "user": {
                "id": user.user_id,
                "email": user.email,
                "role": "user"
            }
        }, None

    @staticmethod
    def _handle_failed_login(user, email, request):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
            user.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)
        user.save()
        return UserAuthService._log_and_fail(user, email, request, "Invalid credentials")

    @staticmethod
    def _log_and_fail(user, email, request, reason):
        if request:
            AuditLogService.log_login_attempt(
                user_type="USER",
                user_id=user.user_id if user else None,
                email=email,
                request=request,
                success=False,
                failure_reason=reason
            )
        return None, reason

    @staticmethod
    def user_refresh_token(refresh_token, request=None):
        """
        Handle token refresh - update UserSession with new token
        Note: Does NOT invalidate other sessions - only updates the current session token
        """
        try:
            refresh = RefreshToken(refresh_token)
            user_id = refresh.get("user_id")

            if not user_id:
                return None, "Invalid refresh token"

            user = User.objects.filter(
                user_id=user_id,
                deleted_at__isnull=True
            ).first()

            if not user:
                return None, "User not found"

            # Generate new tokens
            refresh["user_id"] = user.user_id
            access_token = str(refresh.access_token)
            session_token_hash = hashlib.sha256(access_token.encode("utf-8")).hexdigest()

            # Update UserSession with new token (keep existing session active)
            ip_address = None
            user_agent = None

            if request:
                ip_address = request.META.get("REMOTE_ADDR")
                user_agent = request.META.get("HTTP_USER_AGENT")

            # Deactivate ALL old sessions for this user (refresh counts as new login from same device)
            # UserSession.objects.filter(
            #     user_id=user.user_id,
            #     is_active=True
            # ).update(is_active=False)
            old_token_hash = hashlib.sha256(old_access_token.encode()).hexdigest()

            UserSession.objects.filter(
                session_token=old_token_hash
            ).update(is_active=False)

            # Create new session
            UserSession.objects.create(
                user_id=user.user_id,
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