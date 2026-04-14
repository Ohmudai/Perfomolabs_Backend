from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone

from core.models import Company
from core.models.admin.admin_users import AdminUser
from core.serializers.company_serializer import CompanySerializer


class CompanyAPI(APIView):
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

    def get(self, request, company_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if company_id:
            company = Company.objects.filter(
                id=company_id,
                deleted_at__isnull=True
            ).first()

            if not company:
                return Response({"error": "Company not found"}, status=404)

            serializer = CompanySerializer(company)
            return Response({"status": "success", "data": serializer.data})

        companies = Company.objects.filter(deleted_at__isnull=True)
        serializer = CompanySerializer(companies, many=True)

        return Response({"status": "success", "data": serializer.data})

    def post(self, request):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error

        name = request.data.get("name")
        tenant_id = request.data.get("tenant_id")

        if not name:
            return Response({"error": "Name is required"}, status=400)

        if not tenant_id:
            return Response({"error": "tenant_id is required"}, status=400)

        company = Company.objects.create(
            name=name,
            tenant_id=tenant_id
        )

        serializer = CompanySerializer(company)

        return Response({
            "status": "success",
            "data": serializer.data
        }, status=201)

    def put(self, request, company_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        company = Company.objects.filter(
            id=company_id,
            deleted_at__isnull=True
        ).first()

        if not company:
            return Response({"error": "Company not found"}, status=404)

        company.name = request.data.get("name", company.name)
        company.company_type = request.data.get("company_type", company.company_type)
        company.code = request.data.get("code", company.code)
        company.address = request.data.get("address", company.address)
        company.phone = request.data.get("phone", company.phone)
        company.email = request.data.get("email", company.email)

        company.save()

        serializer = CompanySerializer(company)

        return Response({
            "status": "success",
            "data": serializer.data
        })

    def delete(self, request, company_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        updated = Company.objects.filter(
            id=company_id,
            deleted_at__isnull=True
        ).update(deleted_at=timezone.now())

        if not updated:
            return Response({"error": "Company not found"}, status=404)

        return Response({
            "status": "success",
            "message": "Company deleted"
        })