from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from core.models.admin.admin_users import AdminUser
from core.serializers.admin_user_serializer import AdminUserSerializer


class AdminUserAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]

        try:
            decoded = AccessToken(token)
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id") or decoded.get("id")

        if not user_id:
            return None, Response({"error": "Invalid token"}, status=401)

        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first() or AdminUser.objects.filter(id=user_id).first()

        if not admin_user:
            return None, Response({"error": "User not found"}, status=401)

        if not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None


    def get(self,request,id=None):
        try:
            _,error_response = self.get_admin_user(request)
            if (error_response):
                return error_response
            
            if id:
                admin_user = AdminUser.objects.filter(admin_user_id=id, deleted_at__isnull=True).first()
                if not admin_user:
                    return Response({"error": "Admin user not found"}, status=404)
                serializer = AdminUserSerializer(admin_user)
                return Response(
                    {
                        "status": "success",
                        "data": serializer.data
                    }
        
                )
            users = AdminUser.objects.filter(deleted_at__isnull=True)
            serializer = AdminUserSerializer(users, many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
        
