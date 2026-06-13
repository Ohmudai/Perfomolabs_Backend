from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from core.models import User

class UserMixin:
    """
    Mixin to extract admin user from JWT token
    """
    
    def get_user(self, request):
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)
        
        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)
            
            user_id = decoded.get("user_id")
            
            user = User.objects.filter(user_id=user_id).first()
            
            if not user:
                return None, Response({"error": "Forbidden"}, status=403)
            
            return user, None
        
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)
    
    def get_user_or_error(self, request):
        """
        Returns admin user or raises exception with error response
        """
        user, error_response = self.get_user(request)
        if error_response:
            return None, error_response
        return user, None
    
    def get_user_tenat_id(self, request):
        """
        Returns admin user or raises exception with error response
        """
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id:
            return tenant_id, None

        user, error_response = self.get_user(request)
        if error_response:
            return None, error_response

        return user.tenant_id, None
    def get_current_user(self, request):
        """
        Returns admin user or raises exception with error response
        """
        user, error_response = self.get_user(request)
        if error_response:
            return None, error_response
        return user.user_id, None