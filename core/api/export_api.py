from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from core.models import ExportJob
from core.tasks import generate_tenant_backup
from core.mixins.admin_user_mixin import AdminUserMixin

class CompanyDatabaseExportAPIView(APIView, AdminUserMixin):

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request, tenant_id=None):
        admin_user, error = self.get_admin_user_or_error(request)
        if error:
            return error
        if not tenant_id:
            return Response(
                {"error": "tenant_id is required"},
                status=400
            )
        job = ExportJob.objects.create(
            tenant_id=tenant_id,
            status="PENDING"
        )
        # generate_tenant_backup.delay(job.id)
        generate_tenant_backup.apply_async(
            args=[job.id],
            queue='exports'
        )
        return Response(
            {
                "message": "Export started successfully",
                "job_id": job.id,
                "status": "PENDING"
            },
            status=202
        )