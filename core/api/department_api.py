from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Department
from core.models.admin.admin_users import AdminUser

class DepartmentAPI(APIView):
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

    def get(self, request, department_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error
        if department_id:
            department = Department.objects.filter(id=department_id, deleted_at__isnull=True).first()
            if not department:
                return Response({"error": "Department not found"}, status=404)
            return Response({"status": "success", "data": {"id": department.id, "name": department.name}})
        departments = list(Department.objects.filter(deleted_at__isnull=True).values("id", "name"))
        return Response({"status": "success", "data": departments})

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error
        name = request.data.get("name")
        if not name:
            return Response({"error": "Name is required"}, status=400)
        department = Department.objects.create(name=name)
        return Response({"status": "success", "data": {"id": department.id, "name": department.name}}, status=201)

    def put(self, request, department_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        department = Department.objects.filter(id=department_id, deleted_at__isnull=True).first()
        if not department:
            return Response({"error": "Department not found"}, status=404)
        department.name = request.data.get("name", department.name)
        department.save()
        return Response({"status": "success", "message": "Department updated"})

    def delete(self, request, department_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        department = Department.objects.filter(id=department_id, deleted_at__isnull=True).first()
        if not department:
            return Response({"error": "Department not found"}, status=404)
        department.deleted_at = timezone.now()
        department.save()
        return Response({"status": "success", "message": "Department deleted"})