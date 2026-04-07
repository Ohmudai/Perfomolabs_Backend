from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from core.models.admin.admin_users import AdminUser
from core.models import User

class ClientUserListAPI(APIView):

    authentication_classes = []
    permission_classes = []

    def get(self, request):
        try:
            auth_header = request.headers.get("Authorization")

            if not auth_header:
                return Response({"error": "No token"}, status=401)

            token = auth_header.split(" ")[1]

            decoded = AccessToken(token)

            user_id = decoded.get("user_id")

            if not user_id:
                return Response({"error": "Invalid token"}, status=401)

            admin_user = AdminUser.objects.filter(
                admin_user_id=user_id
            ).first()

            if not admin_user:
                return Response({"error": "User not found"}, status=401)

            if not admin_user.is_super_admin:
                return Response({"error": "Forbidden"}, status=403)

            
            users = list(User.objects.all().values("user_id","username","tenant_id", "email", "first_name", "last_name", "phone_number","designation"))

            return Response({
                "status": "success",
                "data": users
            })

        except Exception as e:
            print("ERROR:", str(e))
            return Response({
                "status": "error",
                "message": str(e)
            }, status=500)