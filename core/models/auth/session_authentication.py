from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
import hashlib

from core.models.auth.user_session import UserSession
from core.models.user.users import User


class SessionAuthentication(JWTAuthentication):
    """
    Custom JWT Authentication that handles:
    1. user_id and admin_user_id fields (custom user lookup)
    2. Session validation (single device login feature)
    
    This provides JWT + session management for single-device login.
    """

    def get_user(self, validated_token):
        """
        Override to use user_id or admin_user_id instead of default id.
        This is required because the system uses custom ID fields.
        """
        user_id = validated_token.get("user_id") or validated_token.get("admin_user_id")

        if not user_id:
            raise AuthenticationFailed("Invalid token")

        # Check if it's admin or regular user
        if validated_token.get("admin_user_id"):
            from core.models.admin.admin_users import AdminUser
            try:
                user = AdminUser.objects.get(admin_user_id=user_id)
            except AdminUser.DoesNotExist:
                raise AuthenticationFailed("User not found")
        else:
            try:
                user = User.objects.get(user_id=user_id)
            except User.DoesNotExist:
                raise AuthenticationFailed("User not found")

        return user

    def authenticate(self, request):
        """
        Authenticate the request using JWT and validate session.
        This enforces single-device login.
        """
        header = request.headers.get("Authorization")

        if not header:
            header = request.GET.get("Authorization")

        if not header:
            return None

        try:
            raw_token = header.split(" ")[-1]
        except:
            raise AuthenticationFailed("Invalid token format")

        # Inject for JWTAuthentication
        request.META["HTTP_AUTHORIZATION"] = header

        validated = super().authenticate(request)

        if validated is None:
            return None

        user, validated_token = validated

        # SESSION CHECK - Enforce single device login
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        session = UserSession.objects.filter(
            session_token=token_hash,
            is_active=True,
            expires_at__gt=timezone.now()
        ).first()

        if not session:
            raise AuthenticationFailed(
                "Session expired or logged in from another device"
            )

        return user, validated_token


# Patch JWTAuthentication to include session validation and custom user lookup
# This allows using 'rest_framework_simplejwt.authentication.JWTAuthentication' in settings
# while maintaining single-device login feature

original_authenticate = JWTAuthentication.authenticate

def patched_authenticate(self, request):
    """
    Patched authenticate method that adds session validation.
    """
    header = request.headers.get("Authorization")

    if not header:
        header = request.GET.get("Authorization")

    if not header:
        return None

    try:
        raw_token = header.split(" ")[-1]
    except:
        raise AuthenticationFailed("Invalid token format")

    # Inject for JWTAuthentication
    request.META["HTTP_AUTHORIZATION"] = header

    # Call original authenticate
    validated = original_authenticate(self, request)

    if validated is None:
        return None

    user, validated_token = validated
    
    # Custom user lookup for user_id/admin_user_id
    user_id = validated_token.get("user_id") or validated_token.get("admin_user_id")
    
    if not user_id:
        raise AuthenticationFailed("Invalid token")
    
    # Get the correct user based on token claims
    if validated_token.get("admin_user_id"):
        from core.models.admin.admin_users import AdminUser
        try:
            user = AdminUser.objects.get(admin_user_id=user_id)
        except AdminUser.DoesNotExist:
            raise AuthenticationFailed("User not found")
    else:
        try:
            user = User.objects.get(user_id=user_id)
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")

    # SESSION CHECK - Enforce single device login
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    session = UserSession.objects.filter(
        session_token=token_hash,
        is_active=True,
        expires_at__gt=timezone.now()
    ).first()

    if not session:
        raise AuthenticationFailed(
            "Session expired or logged in from another device"
        )

    return user, validated_token


JWTAuthentication.authenticate = patched_authenticate
