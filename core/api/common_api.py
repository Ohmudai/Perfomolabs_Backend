# core/api/common_api.py

from rest_framework.views import APIView
from rest_framework.response import Response
from core.models import Tenant, Company, Department, Role

class TenantListAPI(APIView):
    permission_classes = []

    def get(self, request):
        try:
            tenants = Tenant.objects.filter(deleted_at__isnull=True).values("id", "name", "subdomain")
            return Response({"status": "success", "data": list(tenants)})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)


class CompanyListAPI(APIView):
    permission_classes = []

    def get(self, request):
        try:
            companies = Company.objects.filter(deleted_at__isnull=True).values(
                "id",
                "tenant_id",
                "name",
                "company_type",
                "code",
                "tax_id",
                "registration_number",
                "is_primary",
                "address",
                "phone",
                "email",
                "website",
                "created_at",
                "updated_at"
            )
            return Response({"status": "success", "data": list(companies)})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)


class DepartmentListAPI(APIView):
    permission_classes = []

    def get(self, request):
        try:
            departments = Department.objects.filter(deleted_at__isnull=True).values(
                "id",
                "tenant_id",
                "company_id",
                "name",
                "code",
                "manager_id",
                "cost_center_code",
                "description",
                "is_active",
                "created_at",
                "updated_at"
            )
            return Response({"status": "success", "data": list(departments)})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)

class RoleListAPI(APIView):
    permission_classes = []

    def get(self, request):
        try:
            roles = Role.objects.filter(deleted_at__isnull=True).values(
                "id",
                "tenant_id",
                "name",
                "slug",
                "permissions",
                "is_system_role",
                "description",
                "created_at",
                "updated_at"
            )
            return Response({"status": "success", "data": list(roles)})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)