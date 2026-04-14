from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Company
from core.models.admin.admin_users import AdminUser

class CompanyAPI(APIView):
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

    def get(self, request, company_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error
        if company_id:
            company = Company.objects.filter(id=company_id, deleted_at__isnull=True).first()
            if not company:
                return Response({"error": "Company not found"}, status=404)
            return Response({"status": "success", "data": {"id": company.id, "name": company.name}})
        companies = list(Company.objects.filter(deleted_at__isnull=True).values("id", "name"))
        return Response({"status": "success", "data": companies})

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error
        name = request.data.get("name")
        tenant_id = request.data.get("tenant_id")
        if not name:
            return Response({"error": "Name is required"}, status=400)
        company = Company.objects.create(name=name, tenant_id=tenant_id )
        return Response({"status": "success", "data": {"id": company.id, "name": company.name}}, status=201)

    def put(self, request, company_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        company = Company.objects.filter(id=company_id, deleted_at__isnull=True).first()
        if not company:
            return Response({"error": "Company not found"}, status=404)
        company.name = request.data.get("name", company.name)
        company.save()
        return Response({"status": "success", "message": "Company updated"})

    def delete(self, request, company_id):
        _, error = self.get_admin_user(request)
        if error:
            return error
        company = Company.objects.filter(id=company_id, deleted_at__isnull=True).first()
        if not company:
            return Response({"error": "Company not found"}, status=404)
        company.deleted_at = timezone.now()
        company.save()
        return Response({"status": "success", "message": "Company deleted"})