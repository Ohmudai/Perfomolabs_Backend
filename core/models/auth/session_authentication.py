from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone

from core.models.auth.user_session import UserSession
from core.models.user.users import User


class SessionAuthentication(JWTAuthentication):

    def get_user(self, validated_token):
        """
        Override to use user_id instead of default id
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

        #  SESSION CHECK
        session = UserSession.objects.filter(
            session_token=raw_token,
            is_active=True,
            expires_at__gt=timezone.now()
        ).first()

        if not session:
            raise AuthenticationFailed(
                "Session expired or logged in from another device"
            )

        return user, validated_token