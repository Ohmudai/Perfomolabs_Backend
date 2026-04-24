from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import OuterRef, Subquery
from rest_framework_simplejwt.tokens import AccessToken
from core.models.admin.admin_users import AdminUser
from core.models import User, Company
from django.utils import timezone
import bcrypt
from django.db.models import Q
from django.db.models import OuterRef, Subquery
from core.models import Role
from core.models import Permission


class ClientUserAPI(APIView):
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
      
        user_id = decoded.get("user_id") or decoded.get("admin_user_id") or decoded.get("id") or decoded.get("admin_user_id")

        if not user_id:
            return None, Response({"error": "Invalid token"}, status=401)

        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first() or AdminUser.objects.filter(id=user_id).first()
        if not admin_user:
            return None, Response({"error": "User not found"}, status=401)
        if not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None
    
    def get(self, request, user_id=None):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response
            if user_id:  
                user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
                if not user:
                    return Response({"error": "User not found"}, status=404)

                return Response({
                    "status": "success",
                    "data": {
                        "user_id": user.user_id,
                        "username": user.username,
                        "email": user.email,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "phone_number": user.phone_number,
                        "designation": user.designation,
                        "employee_id": user.employee_id,
                        "status_id": user.status_id,
                        "tenant_id": user.tenant_id,
                        "company_id": user.company_id,
                        "department_id": user.department_id,
                        "role_id": user.role_id,
                        "role": "User"
                    }
                })

            else:  
                company_subquery = Company.objects.filter(
                    tenant_id=OuterRef('tenant_id')
                ).values('name')[:1]

               
                email_filter = request.GET.get('email', '').strip()
                name_filter = request.GET.get('name', '').strip()

                
                users_queryset = User.objects.filter(deleted_at__isnull=True).annotate(
                    company_name=Subquery(company_subquery)
                )

                
                if email_filter:
                    users_queryset = users_queryset.filter(email__icontains=email_filter)

                
                if name_filter:
                    users_queryset = users_queryset.filter(
                        Q(first_name__icontains=name_filter) |
                        Q(last_name__icontains=name_filter)
                    )

              
                users_queryset = users_queryset.order_by('first_name', 'last_name')

                
                users = list(
                    users_queryset.values(
                        "user_id",
                        "username",
                        "tenant_id",
                        "company_name",
                        "email",
                        "first_name",
                        "last_name",
                        "phone_number",
                        "designation",
                        "role_id",
                        "role__name"
                    )
                )

                return Response({"status": "success", "data": users})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)
    
    def get_normal_users(self, request):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            company_subquery = Company.objects.filter(
                tenant_id=OuterRef('tenant_id')
            ).values('name')[:1]
    
            email_filter = request.GET.get('email', '').strip()
            name_filter = request.GET.get('name', '').strip()
            users_queryset = User.objects.filter(deleted_at__isnull=True, role__name__iexact="USER").annotate(company_name=Subquery(company_subquery) )
            if email_filter:
                users_queryset = users_queryset.filter(email__icontains=email_filter)

            if name_filter:
                users_queryset = users_queryset.filter(
                    Q(first_name__icontains=name_filter) |
                    Q(last_name__icontains=name_filter)
                )

            users_queryset = users_queryset.order_by('first_name', 'last_name')
            users = list(
                users_queryset.values(
                    "user_id",
                    "username",
                    "tenant_id",
                    "company_name",
                    "email",
                    "first_name",
                    "last_name",
                    "phone_number",
                    "designation",
                    "role_id"
                )
            )

            return Response({"status": "success", "data": users})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)
    def get_normal_users(self, request):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            company_subquery = Company.objects.filter(
                tenant_id=OuterRef('tenant_id')
            ).values('name')[:1]
    
            email_filter = request.GET.get('email', '').strip()
            name_filter = request.GET.get('name', '').strip()
            users_queryset = User.objects.filter(deleted_at__isnull=True, role__name__iexact="USER").annotate(company_name=Subquery(company_subquery) )
            if email_filter:
                users_queryset = users_queryset.filter(email__icontains=email_filter)

            if name_filter:
                users_queryset = users_queryset.filter(
                    Q(first_name__icontains=name_filter) |
                    Q(last_name__icontains=name_filter)
                )

            users_queryset = users_queryset.order_by('first_name', 'last_name')
            users = list(
                users_queryset.values(
                    "user_id",
                    "username",
                    "tenant_id",
                    "company_name",
                    "email",
                    "first_name",
                    "last_name",
                    "phone_number",
                    "designation"
                )
            )

            return Response({"status": "success", "data": users})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)

    def patch(self, request, user_id):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
            if not user:
                return Response({"error": "User not found"}, status=404)

            for key, value in request.data.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            user.save()

            return Response({"status": "success", "message": "User updated"})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)

    def put(self, request, user_id):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
            if not user:
                return Response({"error": "User not found"}, status=404)

            fields = [
                "username", "email", "first_name", "last_name",
                "phone_number", "designation", "tenant_id",
                "employee_id", "status_id", "company_id",
                "department_id", "role_id", "password"
            ]

            for field in fields:
                if field in request.data:
                    value = request.data[field]
                    
                    if field == "password":
                        if value and value.strip():
                            user.password_hash = bcrypt.hashpw(
                                value.encode("utf-8"),
                                bcrypt.gensalt()
                            ).decode("utf-8")
                    else:
                        setattr(user, field, value)
            user.save()
            return Response({"status": "success", "message": "User updated"})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)
        

    def post(self, request):
        try:
            admin_user, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            data = request.data

            required_fields = ["username", "email", "password"]
            for field in required_fields:
                if not data.get(field):
                    return Response({"error": f"{field} is required"}, status=400)

            if User.objects.filter(email=data["email"], deleted_at__isnull=True).exists():
                return Response({"error": "User already exists with this email"}, status=400)

            user = User.objects.create(
                username=data.get("username"),
                email=data.get("email"),
                password_hash=bcrypt.hashpw(
                    data.get("password").encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8"),
                first_name=data.get("first_name"),
                last_name=data.get("last_name"),
                phone_number=data.get("phone_number"),
                designation=data.get("designation"),

                tenant_id=data.get("tenant_id"),
                company_id=data.get("company_id"),
                department_id=data.get("department_id"),
                role_id=data.get("role_id"),

                status_id=data.get("status_id", 1),
                created_by=admin_user.admin_user_id
            )
            return Response({
                "status": "success",
                "message": "User created successfully",
                "data": {
                    "user_id": user.user_id,
                    "email": user.email
                }
            }, status=201)

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)   
    
    def delete(self, request, user_id):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
            if not user:
                return Response({"error": "User not found"}, status=404)

            user.deleted_at = timezone.now()
            user.save()

            return Response({"status": "success", "message": "User deleted"})

        except Exception as e:
            print("ERROR:", str(e))
            return Response({"status": "error", "message": str(e)}, status=500)
        
        
class UserPermissionAssignAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, user_id):
        # not used
        return Response({"error": "Method not allowed"}, status=405)

    def post(self, request, user_id):
        _, error = ClientUserAPI().get_admin_user(request)
        if error:
            return error

        user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        incoming_permissions = request.data.get("permissions", [])

        if not isinstance(incoming_permissions, list):
            return Response({"error": "permissions must be list"}, status=400)

        valid_permissions = list(
            Permission.objects.filter(
                slug__in=incoming_permissions,
                deleted_at__isnull=True
            ).values_list("slug", flat=True)
        )

        if set(incoming_permissions) != set(valid_permissions):
            return Response({"error": "Invalid permissions"}, status=400)

        existing = user.permissions if isinstance(user.permissions, list) else []

        user.permissions = list(set(existing + valid_permissions))
        user.save()

        return Response({
            "status": "success",
            "message": "Permissions assigned to user"
        })
    
class UserPermissionRemoveAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, user_id):
        _, error = ClientUserAPI().get_admin_user(request)
        if error:
            return error

        user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        remove_permissions = request.data.get("permissions", [])

        if not isinstance(remove_permissions, list):
            return Response({"error": "permissions must be list"}, status=400)

        existing = user.permissions if isinstance(user.permissions, list) else []

        user.permissions = [p for p in existing if p not in remove_permissions]
        user.save()

        return Response({
            "status": "success",
            "message": "Permissions removed from user"
        })

class UserPermissionListAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, user_id):
        _, error = ClientUserAPI().get_admin_user(request)
        if error:
            return error

        user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        role_permissions = []
        if user.role and isinstance(user.role.permissions, list):
            role_permissions = user.role.permissions

        user_permissions = user.permissions if isinstance(user.permissions, list) else []

        combined = list(set(role_permissions + user_permissions))

        permission_data = list(
            Permission.objects.filter(
                slug__in=combined,
                deleted_at__isnull=True
            ).values("id", "name", "slug", "module")
        )

        return Response({
            "status": "success",
            "data": permission_data
        })