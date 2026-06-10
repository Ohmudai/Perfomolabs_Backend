from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone

from core.models import Permission, Role
from core.models.user.users import User
from core.models.admin.admin_users import AdminUser


class PermissionAPI(APIView):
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

        user_id = decoded.get("user_id") or decoded.get("admin_user_id")

        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()
        if not admin_user or not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

   
    def get(self, request, permission_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if permission_id:
            permission = Permission.objects.filter(
                id=permission_id,
                deleted_at__isnull=True
            ).first()

            if not permission:
                return Response({"error": "Permission not found"}, status=404)

            return Response({
                "status": "success",
                "data": {
                    "id": permission.id,
                    "name": permission.name,
                    "slug": permission.slug,
                    "module": permission.module,
                    "description": permission.description
                }
            })

        permissions = list(
            Permission.objects.filter(deleted_at__isnull=True)
            .values("id", "name", "slug", "module")
        )

        return Response({
            "status": "success",
            "data": permissions
        })

   
    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error

        name = request.data.get("name")
        slug = request.data.get("slug")
        module = request.data.get("module")

        if not name or not slug or not module:
            return Response({"error": "name, slug, module required"}, status=400)

        if Permission.objects.filter(slug=slug).exists():
            return Response({"error": "Slug already exists"}, status=400)

        permission = Permission.objects.create(
            name=name,
            slug=slug,
            module=module,
            description=request.data.get("description")
        )

        return Response({
            "status": "success",
            "data": {
                "id": permission.id,
                "name": permission.name,
                "slug": permission.slug
            }
        }, status=201)

   
    def put(self, request, permission_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        permission = Permission.objects.filter(
            id=permission_id,
            deleted_at__isnull=True
        ).first()

        if not permission:
            return Response({"error": "Permission not found"}, status=404)

        permission.name = request.data.get("name", permission.name)
        permission.module = request.data.get("module", permission.module)
        permission.description = request.data.get("description", permission.description)

        # DO NOT update slug (important)
        permission.save()

        return Response({
            "status": "success",
            "message": "Permission updated"
        })

    # SOFT DELETE
    def delete(self, request, permission_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        permission = Permission.objects.filter(
            id=permission_id,
            deleted_at__isnull=True
        ).first()

        if not permission:
            return Response({"error": "Permission not found"}, status=404)

        slug = permission.slug

        # check in roles
        roles = Role.objects.filter(tenant=tenant_id, deleted_at__isnull=True)
        for role in roles:
            if isinstance(role.permissions, list) and slug in role.permissions:
                return Response(
                    {"error": "Permission is used in roles"},
                    status=400
                )

        # check in users
        users = User.objects.filter(tenant=tenant_id, deleted_at__isnull=True)
        for user in users:
            if isinstance(user.permissions, list) and slug in user.permissions:
                return Response(
                    {"error": "Permission is used in users"},
                    status=400
                )

        permission.deleted_at = timezone.now()
        permission.save()

        return Response({
            "status": "success",
            "message": "Permission deleted"
        })