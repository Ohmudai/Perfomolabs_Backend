from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from core.models import AdminUser

class AdminUserMixin:
    def get_user(self, request):
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)
        
        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)
            
            user_id = decoded.get("admin_user_id")
            
            admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()
            
            if not admin_user:
                return None, Response({"error": "Forbidden"}, status=403)
            
            return admin_user, None
        
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)
    
    def get_admin_user_or_error(self, request):
        admin_user, error_response = self.get_user(request)
        if error_response:
            return None, error_response
        return admin_user, None
    
    def get_current_user(self, request):
        admin_user, error_response = self.get_user(request)
        if error_response:
            return None, error_response
        return admin_user.user_id, None