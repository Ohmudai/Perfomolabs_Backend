from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Role
from core.models.admin.admin_users import AdminUser
from core.models.user.users import User
from core.models import Permission
from core.models.company import Company
from django.db.models import F

class RoleAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
        decoded = AccessToken(token)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id")

        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()

        if not admin_user or not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

    def get(self, request, role_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error
        if role_id:
            role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
            if not role:
                return Response({"error": "Role not found"}, status=404)
            return Response({
                "status": "success",
                "data": {
                    "id": role.id,
                    "name": role.name,
                    # "tenant_id": role.tenant.id,
                    # "tenant_name": role.tenant.name,
                    "company_id":  role.company.id if role.company else None,
                    "company_name": role.company.name if role.company else None,
                    "type": role.type if role.company else "user", 
                    # "permissions": role.permissions
                }
            })
        roles = list(
            Role.objects.filter(deleted_at__isnull=True)
            .values("id", "name", "company_id","company__name", "type", "permissions")
        )
        return Response({"status": "success", "data": roles})

    def post(self, request):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error

        name = request.data.get("name")
        # tenant = admin_user.tenant_id
        role_type=request.data.get("type")
        company = request.data.get("company_id")
        permissions = request.data.get("permissions", [])

        if not name:
            return Response({"error": "Name is required"}, status=400)
        # if not tenant:
        #     return Response({"error": "Tenant is required"}, status=400)
        if not Company.objects.filter(id=company).exists():
            return Response({"error": "Invalid company"}, status=400)

        role = Role.objects.create(
            name=name,
            slug=name.lower().replace(" ", "-"),
            type=role_type,
            # tenant_id=tenant,
            company_id=company,
            permissions=permissions
        )

        return Response({
            "status": "success",
            "data": {
                "id": role.id,
                "name": role.name,
                "type": role.type,
                # "tenant_id": role.tenant_id,
                "company_id": role.company_id,
                "permissions": role.permissions
            }
        }, status=201)

    def put(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)
        
        role.name = request.data.get("name", role.name)
        role.type = request.data.get("type", role.type)
        # role.tenant_id = request.data.get("tenant_id", role.tenant_id)
        
        # permissions = request.data.get("permissions", role.permissions)

        new_company = request.data.get("company_id")
        if new_company and not Company.objects.filter(id=new_company).exists():
            return Response({"error": "Invalid company"}, status=400)
        role.company_id = new_company or role.company_id

        # if permissions:
        #     valid_permissions = Permission.objects.filter(
        #         slug__in=permissions
        #     ).values_list("slug", flat=True)

        #     if set(permissions) != set(valid_permissions):
        #         return Response({"error": "Invalid permissions"}, status=400)

        # role.permissions = permissions
        role.save()

        return Response({"status": "success", "message": "Role updated"})

    def delete(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error

        role_ids = request.data.get("role_ids", [])

        if not role_ids:
            return Response({"error": "role_ids is required"}, status=400)

        updated_count = Role.objects.filter(
            id__in=role_ids,
            deleted_at__isnull=True
        ).update(
            deleted_at=timezone.now()
        )

        if updated_count == 0:
            return Response({"error": "No roles found to delete"}, status=404)

        return Response({
            "status": "success",
            "message": f"{updated_count} roles deleted"
        })
    
class RolePermissionAssignAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
        decoded = AccessToken(token)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id")
        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()

        if not admin_user or not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

    def post(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)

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

        existing = role.permissions if isinstance(role.permissions, list) else []

        role.permissions = list(set(existing + valid_permissions))
        role.save()

        return Response({
            "status": "success",
            "message": "Permissions assigned to role"
        })
    
class RolePermissionRemoveAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
        decoded = AccessToken(token)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id")
        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()

        if not admin_user or not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

    def post(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)

        remove_permissions = request.data.get("permissions", [])

        if not isinstance(remove_permissions, list):
            return Response({"error": "permissions must be list"}, status=400)

        existing = role.permissions if isinstance(role.permissions, list) else []

        role.permissions = [p for p in existing if p not in remove_permissions]
        role.save()

        return Response({
            "status": "success",
            "message": "Permissions removed from role"
        })
    
class RolePermissionListAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
        decoded = AccessToken(token)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id")
        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()

        if not admin_user or not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

    def get(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)

        permissions = role.permissions if isinstance(role.permissions, list) else []

        permission_data = list(
            Permission.objects.filter(
                slug__in=permissions,
                deleted_at__isnull=True
            ).values("id", "name", "slug", "module")
        )

        return Response({
            "status": "success",
            "data": permission_data
        })