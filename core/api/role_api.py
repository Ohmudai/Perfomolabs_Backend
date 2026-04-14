from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Role
from core.models.admin.admin_users import AdminUser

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
            return Response({"status": "success", "data": {"id": role.id, "name": role.name}})
        roles = list(Role.objects.filter(deleted_at__isnull=True).values("id", "name"))
        return Response({"status": "success", "data": roles})

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error
        name = request.data.get("name")
        if not name:
            return Response({"error": "Name is required"}, status=400)
        role = Role.objects.create(name=name)
        return Response({"status": "success", "data": {"id": role.id, "name": role.name}}, status=201)

    def put(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)
        role.name = request.data.get("name", role.name)
        role.save()
        return Response({"status": "success", "message": "Role updated"})

    def delete(self, request, role_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        role = Role.objects.filter(id=role_id, deleted_at__isnull=True).first()
        if not role:
            return Response({"error": "Role not found"}, status=404)
        role.deleted_at = timezone.now()
        role.save()
        return Response({"status": "success", "message": "Role deleted"})