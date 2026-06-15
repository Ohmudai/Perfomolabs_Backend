from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Role
from core.models.admin.admin_users import AdminUser
from core.models import Permission, Tenant
from core.models.company import Company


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
                    "company_id": role.company.id if role.company else None,
                    "company_name": role.company.name if role.company else None,
                    "type": role.type if role.type else "user"
                }
            })

        roles = list(
            Role.objects.filter(deleted_at__isnull=True).order_by('-id')
            .values("id", "name", "company_id", "company__name", "type", "permissions")
        )

        return Response({"status": "success", "data": roles})

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error

        name = request.data.get("name")
        role_type = request.data.get("type")
        company_id = request.data.get("company_id")
        permissions = request.data.get("permissions", [])

        if not name:
            return Response({"error": "Name is required"}, status=400)

        if not Company.objects.filter(id=company_id).exists():
            return Response({"error": "Invalid company"}, status=400)

        tenant_id = (
            Tenant.objects
            .filter(company_id=company_id)
            .order_by("-id")
            .values_list("id", flat=True)
            .first()
        )
        if not tenant_id:
            return Response({"error": "Tenant not found"}, status=400)
        name = name.strip()
        existing_role = Role.objects.filter(
            name__iexact=name,
            company_id=company_id,
            tenant_id=tenant_id,
            deleted_at__isnull=True
        ).exists()

        if existing_role:
            return Response(
                {"error": "Role already exists for this company"},
                status=400
            )

        role = Role.objects.create(
            name=name,
            slug=name.lower().replace(" ", "-"),
            type=role_type,
            tenant_id=tenant_id,
            company_id=company_id,
            permissions=permissions
        )

        return Response({
            "status": "success",
            "data": {
                "id": role.id,
                "name": role.name,
                "type": role.type,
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

        new_company = request.data.get("company_id")
        tenant_id = (
            Tenant.objects
            .filter(company_id=new_company)
            .order_by("-id")
            .values_list("id", flat=True)
            .first()
        )
        if not tenant_id:
            return Response({"error": "Tenant not found"}, status=400)

        if new_company:
            if not Company.objects.filter(id=new_company).exists():
                return Response({"error": "Invalid company"}, status=400)

            role.company_id = new_company

            new_tenant = (
                Tenant.objects
                .filter(company_id=new_company)
                .order_by("-id")
                .values_list("id", flat=True)
                .first()
            )

            role.tenant_id = new_tenant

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
        ).update(deleted_at=timezone.now())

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

        role.permissions = list(dict.fromkeys(existing + valid_permissions))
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