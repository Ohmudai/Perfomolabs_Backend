from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken
import bcrypt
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
            users = AdminUser.objects.filter(deleted_at__isnull=True).order_by('-admin_user_id')
            serializer = AdminUserSerializer(users, many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
        

    def post(self, request):
        print("AdminUserAPI POST called with data:", request.data)
        message ="User created successfully"
        try:
            admin_user, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            data = request.data

            required_fields = ["username", "password"]
            for field in required_fields:
                if not data.get(field):
                    return Response({"error": f"{field} is required"}, status=400)

            if  data.get('email'):
                if AdminUser.objects.filter(email=data["email"], deleted_at__isnull=True).exists():
                    return Response({"error": "Admin user already exists with this email"}, status=400)
            

            username=(data.get('username') or '').strip()
            if not username:
                 username = f"{data.get('first_name', '').strip()}.{data.get('last_name', '').strip()}".strip('.').lower()

            base_username = username
            counter=1
            max_attempts =100
            was_modified=False

            while AdminUser.objects.filter(username=username).exists():
                if counter >max_attempts:
                    raise Exception("unable to generate unique username. Exceeded more than 100 attempts")
                
                username=f"{base_username}{counter}"
                counter+=1
                was_modified =True
             

            user = AdminUser.objects.create(
                username=username,
                email=data.get("email"),
                password_hash=bcrypt.hashpw(
                    data.get("password").encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8"),
                first_name=data.get("first_name"),
                last_name=data.get("last_name"),
                phone=data.get("phone"),
                is_active=data.get("is_active", True),
                is_super_admin=data.get("is_super_admin", True),
                role_id=data.get("role_id", 4),
                created_by=admin_user.admin_user_id
            )
  
            if was_modified and user.email:
                    message ="Username already existed, so it was auto-adjusted and request reset password email is sent to the user"
                    print(message)
            if was_modified and (not user.email):
                    message="Username already existed, so it was auto-adjusted "
            return Response({
                "status": "success",
                "message": message,
                "data": {
                    "admin_user_id": user.admin_user_id,
                    "email": user.email
                }
            }, status=201)

        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)


    def put(self, request, id):
        try:
            admin_user, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            user = AdminUser.objects.filter(admin_user_id=id, deleted_at__isnull=True).first()
            if not user:
                return Response({"error": "Admin user not found"}, status=404)

            data = request.data

            if data.get("email") and AdminUser.objects.filter(email=data["email"], deleted_at__isnull=True).exclude(admin_user_id=id).exists():
                return Response({"error": "Admin user already exists with this email"}, status=400)

            for field in ["username", "email", "first_name", "last_name", "phone", "is_active", "is_super_admin", "role_id"]:
                if field in data:
                    setattr(user, field, data[field])

            if data.get("password"):
                user.password_hash = bcrypt.hashpw(
                    data["password"].encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8")

            user.save()

            serializer = AdminUserSerializer(user)
            return Response(
                {
                    "status": "success",
                    "message": "User updated successfully",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)


    def delete(self, request):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            ids = request.data.get("ids", [])
            if not ids:
                return Response({"error": "No user IDs provided"}, status=400)

            users = AdminUser.objects.filter(admin_user_id__in=ids, deleted_at__isnull=True)
            users_count = users.count()
            if users is None or users_count == 0:
                return Response({"error": "No valid users found to delete"}, status=404)
            users.update(deleted_at = timezone.now())

            return Response({"status": "success", "message": f"{users_count} Users deleted successfully"})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)
        
