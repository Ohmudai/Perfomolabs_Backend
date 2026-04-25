from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import Tenant, Company
from core.models.admin.admin_users import AdminUser
import re


class TenantAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)
        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)
            user_id = decoded.get("user_id") or decoded.get("admin_user_id")
            admin_user = AdminUser.objects.filter(admin_user_id=user_id).first()
            if not admin_user or not admin_user.is_super_admin:
                return None, Response({"error": "Forbidden"}, status=403)
            return admin_user, None
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

    def get(self, request, tenant_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if tenant_id:
            tenant = Tenant.objects.filter(id=tenant_id, deleted_at__isnull=True).select_related("company").first()
            if not tenant:
                return Response({"error": "Tenant not found"}, status=404)

            return Response({
                "status": "success",
                "data": {
                    "id": tenant.id,
                    "name": tenant.name,
                    "company_id": tenant.company.id if tenant.company else None,
                    "company_name": tenant.company.name if tenant.company else None
                }
            })

        tenants_qs = Tenant.objects.filter(deleted_at__isnull=True).select_related("company")

        data = []
        for tenant in tenants_qs:
            data.append({
                "id": tenant.id,
                "name": tenant.name,
                "company_id": tenant.company.id if tenant.company else None,
                "company_name": tenant.company.name if tenant.company else None
            })

        return Response({"status": "success", "data": data})

    def post(self, request, tenant_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if tenant_id:
            return Response({"error": "Invalid URL"}, status=400)

        name = request.data.get("name")
        company_id = request.data.get("company_id")

        if not name:
            return Response({"error": "Name is required"}, status=400)

        if not company_id:
            return Response({"error": "company_id is required"}, status=400)

        company = Company.objects.filter(id=company_id, deleted_at__isnull=True).first()
        if not company:
            return Response({"error": "Invalid company_id"}, status=400)

        base_subdomain = re.sub(r'[^a-z0-9]+', '_', name.lower())
        subdomain = base_subdomain
        count = 1

        while Tenant.objects.filter(subdomain=subdomain).exists():
            subdomain = f"{base_subdomain}_{count}"
            count += 1

        tenant = Tenant.objects.create(
            name=name,
            subdomain=subdomain,
            company=company
        )

        return Response({
            "status": "success",
            "data": {
                "id": tenant.id,
                "name": tenant.name,
                "company_id": company.id,
                "company_name": company.name
            }
        }, status=201)

    def put(self, request, tenant_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        tenant = Tenant.objects.filter(id=tenant_id, deleted_at__isnull=True).first()
        if not tenant:
            return Response({"error": "Tenant not found"}, status=404)

        tenant.name = request.data.get("name", tenant.name)

        company_id = request.data.get("company_id")
        if company_id:
            company = Company.objects.filter(id=company_id).first()
            if not company:
                return Response({"error": "Invalid company_id"}, status=400)
            tenant.company = company

        tenant.save()

        return Response({"status": "success", "message": "Tenant updated"})

    def delete(self, request, tenant_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        tenant = Tenant.objects.filter(id=tenant_id, deleted_at__isnull=True).first()
        if not tenant:
            return Response({"error": "Tenant not found"}, status=404)

        tenant.deleted_at = timezone.now()
        tenant.save()

        return Response({"status": "success", "message": "Tenant deleted"})