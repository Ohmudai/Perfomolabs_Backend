from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework import status
from django.utils import timezone
from core.models import Company, Tenant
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

        queryset = Company.objects.filter(deleted_at__isnull=True)

        if company_id:
            company = queryset.filter(id=company_id).first()

            if not company:
                return Response({"error": "Company not found"}, status=404)

            serializer = CompanySerializer(company)
            return Response({"status": "success", "data": serializer.data})

        serializer = CompanySerializer(queryset, many=True)
        return Response({"status": "success", "data": serializer.data})
    
    def post(self, request):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error

        data = request.data

        # Handle bulk delete if ids provided
        ids = data.get("ids")
        if ids:
            if not isinstance(ids, list):
                return Response({"error": "ids must be a list"}, status=400)
            updated = Company.objects.filter(id__in=ids, deleted_at__isnull=True).update(deleted_at=timezone.now())
            if not updated:
                return Response({"error": "No companies found"}, status=404)
            return Response({"status": "success", "message": f"{updated} companies deleted"})

        name = data.get("name")

        if not name:
            return Response({"error": "Name is required"}, status=400)
    
        existing = Company.objects.filter(
            name=name,
            deleted_at__isnull=True
        ).first()

        if existing:
            return Response(
                {"error": "Company with this name already exists"},
                status=400
            )
        
        company = Company.objects.create(
            name=name,
            company_type=data.get("company_type"),
            code=data.get("code"),
            tax_id=data.get("tax_id"),
            gst_no = data.get("gst_no"),
            hsn_code = data.get("hsn_code"),
            # registration_number=data.get("registration_number"),,
            city=data.get("city"),
            state=data.get("state"),
            country=data.get("country"),
            address=data.get("address"),
            pin_code = data.get("pin_code"),
            phone=data.get("phone"),
            email=data.get("email"),
            website=data.get("website"),
            is_primary=data.get("is_primary", False),
            logo=data.get("logo"),
            favicon=data.get("favicon")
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

        data = request.data

        company = Company.objects.filter(
            id=company_id,
            deleted_at__isnull=True
        ).first()

        if not company:
            return Response({"error": "Company not found"}, status=404)

        new_name = data.get("name")

        if new_name and new_name != company.name:
            existing = Company.objects.filter(
                name=new_name,
                deleted_at__isnull=True
            ).exclude(id=company_id).first()

            if existing:
                return Response(
                    {"error": "Company with this name already exists"},
                    status=400
                )

        company.name = data.get("name", company.name)
        company.company_type = data.get("company_type", company.company_type)
        company.code = data.get("code", company.code)
        company.address = data.get("address", company.address)
        company.phone = data.get("phone", company.phone)
        company.email = data.get("email", company.email)
        company.website = data.get("website", company.website)
        # company.registration_number = data.get("registration_number", company.registration_number)
        company.tax_id = data.get("tax_id", company.tax_id)
        company.gst_no = data.get("gst_no", company.gst_no)
        company.hsn_code = data.get("hsn_code", company.hsn_code)
        company.city = data.get("city", company.city)
        company.state = data.get("state", company.state)
        company.country = data.get("country", company.country)
        company.pin_code = data.get("pin_code", company.pin_code)
        company.is_primary = data.get("is_primary", company.is_primary)
        company.logo = data.get("logo", company.logo)
        company.favicon = data.get("favicon", company.favicon)

        company.save()

        serializer = CompanySerializer(company)

        return Response({
            "status": "success",
            "data": serializer.data
        })

    def delete(self, request, company_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        ids = request.data.get("ids")

        if ids:
            if not isinstance(ids, list):
                return Response(
                    {"error": "ids must be a list"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            updated = Company.objects.filter(
                id__in=ids,
                deleted_at__isnull=True
            ).update(deleted_at=timezone.now())

            if not updated:
                return Response(
                    {"error": "No companies found"},
                    status=status.HTTP_404_NOT_FOUND
                )

            return Response({
                "status": "success",
                "message": f"{updated} companies deleted"
            })

        if company_id:
            updated = Company.objects.filter(
                id=company_id,
                deleted_at__isnull=True
            ).update(deleted_at=timezone.now())

            if not updated:
                return Response(
                    {"error": "Company not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

            return Response({
                "status": "success",
                "message": "Company deleted"
            })

        return Response(
            {"error": "Provide company_id or ids"},
            status=status.HTTP_400_BAD_REQUEST
        )