from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone
from core.models import User
from core.models import Department
from core.models.admin.admin_users import AdminUser
from core.serializers.department_serializer import DepartmentSerializer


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
        admin_user, error = self.get_admin_user(request)
        if error:
            return error

        company_id = request.GET.get("company_id")

        queryset = Department.objects.filter(
            deleted_at__isnull=True
        ).order_by('-id')

        if company_id:
            from core.models import Company

            company = Company.objects.filter(
                id=company_id,
                deleted_at__isnull=True
            ).first()

            if not company:
                return Response(
                    {"error": "Company not found"},
                    status=404
                )

            queryset = queryset.filter(
                # tenant_id=company.tenant_id,
                company_id=company_id
            )

        if department_id:
            department = queryset.filter(id=department_id).first()

            if not department:
                return Response(
                    {"error": "Department not found"},
                    status=404
                )

            serializer = DepartmentSerializer(department)
            return Response({
                "status": "success",
                "data": serializer.data
            })

        serializer = DepartmentSerializer(queryset, many=True)

        return Response({
            "status": "success",
            "data": serializer.data
        })

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error

        serializer = DepartmentSerializer(data=request.data)
        if serializer.is_valid():
            department = Department.objects.create(
                name=serializer.validated_data["name"],
                tenant=serializer.validated_data["tenant"],
                company=serializer.validated_data["company"],
                code=serializer.validated_data["code"],
                description=serializer.validated_data.get("description"),
                cost_center_code=serializer.validated_data.get("cost_center_code"),
                is_active=serializer.validated_data.get("is_active", True),
                manager=serializer.validated_data.get("manager")
            )

            return Response(
                {
                   
                    "status": "success",
                    "data": DepartmentSerializer(department).data
                },
                status=201
            )

        return Response(serializer.errors, status=400)

    def put(self, request,department_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        department = Department.objects.filter(
            id=department_id,
            deleted_at__isnull=True
        ).first()

        if not department:
            return Response({"error": "Department not found"}, status=404)

        department.name = request.data.get("name", department.name)
        department.code = request.data.get("code", department.code)
        department.description = request.data.get("description", department.description)
        department.cost_center_code = request.data.get("cost_center_code", department.cost_center_code)
        department.is_active = request.data.get("is_active", department.is_active)
        department.manager_id =request.data.get("manager", department.manager_id)
        department.save()

        return Response({"status": "success", "message": "Department updated"})

    def delete(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error
        
        department_ids = request.data.get("department_ids",[])
     

        if department_ids is None:
         return Response({"error": "department_ids is required"}, status=400)

        if not isinstance(department_ids, list):
            return Response({"error": "department_ids must be a list"}, status=400)

        if len(department_ids) == 0:
            return Response({"error": "department_ids cannot be empty"}, status=400)

        departments = Department.objects.filter(id__in=department_ids, deleted_at__isnull= True)

        if not departments.exists():
            return Response(
                {"error":"No valid departments found"},
                status=400
            )
        
        count = departments.count()

        departments.update(deleted_at = timezone.now())

        return Response({
            "status":"success",
            "message":f"{count} departments deleted succefully",
        })


