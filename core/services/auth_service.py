import uuid
import bcrypt
import redis
from django.conf import settings
from django.utils import timezone

from core.models.admin.admin_users import AdminUser
from core.models.auth.user_session import UserSession


class AuthService:

    @staticmethod
    def admin_login(username, password, ip_address=None, user_agent=None):

        admin = AdminUser.objects.filter(
            username=username,
            deleted_at__isnull=True
        ).first()

        if not admin:
            return {"success": False, "message": "Invalid credentials"}

        if not admin.is_active:
            return {"success": False, "message": "Account is inactive"}

        # Verify password
        if not bcrypt.checkpw(
            password.encode("utf-8"),
            admin.password_hash.encode("utf-8")
        ):
            return {"success": False, "message": "Invalid credentials"}

        # Generate session token
        session_token = str(uuid.uuid4())
        expiry_time = timezone.now() + timezone.timedelta(hours=24)

        # Save in DB
        UserSession.objects.create(
            user_id=admin.admin_user_id,
            session_token=session_token,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=expiry_time,
        )

        # Save in Redis
        r = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )

        r.setex(
            session_token,
            86400,  # 24 hours
            admin.admin_user_id
        )

        return {
            "success": True,
            "token": session_token,
            "admin_uid": str(admin.admin_uid),
            "username": admin.username
        }
    
    
    @staticmethod
    def admin_logout(session_token):
        """
        Logout admin by invalidating session.
        """

        session = UserSession.objects.filter(
            session_token=session_token,
            is_active=True
        ).first()

        if not session:
            return False, "Invalid or expired session"

        # Deactivate session in DB
        session.is_active = False
        session.save()

        # Try removing Redis session (do NOT fail logout if Redis fails)
        try:
            redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB
            )
            redis_client.delete(session_token)
        except Exception:
            pass

        return True, None