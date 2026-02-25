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
    
    Detection logic:
    1. First check admin_users table
    2. If not found, check users table
    """

    @staticmethod
    def unified_login(email, password):
        """
        Authenticate user and determine user type automatically.
        
        Args:
            email: User's email address
            password: User's password
            
        Returns:
            tuple: (result_dict, error_message)
            - On success: (result_dict, None)
            - On failure: (None, error_message)
        """
        # Step 1: Try admin login first (includes Super Admin, Admin, Admin-User)
        admin_result, admin_error = AuthService.admin_login(email, password)
        
        if admin_result:
            # Re-fetch admin to get is_super_admin status (not returned in login response)
            admin = AdminUser.objects.filter(email=email, deleted_at__isnull=True).first()
            if admin and admin.is_super_admin:
                admin_result["user"]["role"] = "super_admin"
            else:
                admin_result["user"]["role"] = "admin"
            return admin_result, None
        
        # Step 2: If admin not found or failed, try user login
        # Only try user login if admin error is "Invalid credentials" (user doesn't exist in admin table)
        if admin_error == "Invalid credentials":
            user_result, user_error = UserAuthService.user_login(email, password)
            
            if user_result:
                user_result["user"]["role"] = "user"
                return user_result, None
            
            # If user also fails, return the user error
            if user_error:
                return None, user_error
        
        # Return admin error (e.g., account locked, inactive)
        return None, admin_error
