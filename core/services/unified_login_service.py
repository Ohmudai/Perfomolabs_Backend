from core.services.auth_service import AuthService
from core.services.user_auth_service import UserAuthService
from core.models.admin.admin_users import AdminUser


class UnifiedLoginService:
    """
    Unified login service that handles authentication for all user types:
    - Super Admin
    - Admin
    - Admin-User
    - Regular User
    """

    @staticmethod
    def unified_login(email, password, request):
        """
        Authenticate user and determine user type automatically.
        """

        # 1️ Try admin login first
        admin_result, admin_error = AuthService.admin_login(
            email,
            password,
            request
        )

        #  Rate limited (admin)
        if isinstance(admin_error, dict) and admin_error.get("code") == "RATE_LIMITED":
            return None, admin_error

        if admin_result:
            admin = AdminUser.objects.filter(
                email=email,
                deleted_at__isnull=True
            ).first()

            if admin and admin.is_super_admin:
                admin_result["user"]["role"] = "super_admin"
            else:
                admin_result["user"]["role"] = "admin"

            return admin_result, None

        # 2️ Try user login only if admin credentials invalid
        if admin_error == "Invalid credentials":
            user_result, user_error = UserAuthService.user_login(
                email,
                password,
                request
            )

            #  Rate limited (user)
            if isinstance(user_error, dict) and user_error.get("code") == "RATE_LIMITED":
                return None, user_error

            if user_result:
                user_result["user"]["role"] = "user"
                return user_result, None

            if user_error:
                return None, user_error

        return None, admin_error