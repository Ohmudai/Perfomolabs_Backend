from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from core.models import Permission
from core.models.user.users import User
from core.models.admin.admin_users import AdminUser


class EffectivePermissionAPI(APIView):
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

    def get(self, request, user_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        user = User.objects.filter(user_id=user_id, deleted_at__isnull=True).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        # role permissions
        role_permissions = []
        if user.role and isinstance(user.role.permissions, list):
            role_permissions = user.role.permissions

        # user permissions
        user_permissions = user.permissions if isinstance(user.permissions, list) else []

        # combine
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