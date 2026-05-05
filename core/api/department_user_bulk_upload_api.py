from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
import jwt
from django.conf import settings

from core.models import BulkUploadLog, User
from core.services.user_department_bulk_upload_service import UserDepartmentBulkUploadService


class UserBulkDepartmentUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def _get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, "Authorization header missing"

        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            admin_id = payload.get("user_id")
            if not admin_id:
                return None, "Invalid token payload"

            user = User.objects.filter(user_id=admin_id).first()
            if not user:
                return None, "User not found"

            return user, None

        except jwt.ExpiredSignatureError:
            return None, "Token expired"
        except jwt.InvalidTokenError:
            return None, "Invalid token"

    def post(self, request):
        user, error = self._get_admin_user(request)

        if error:
            return Response({"error": error}, status=401)

        file = request.FILES.get("file")

        if not file:
            return Response(
                {"error": "No file provided."},
                status=status.HTTP_400_BAD_REQUEST
            )

        allowed_extensions = (".csv", ".xls", ".xlsx")
        if not file.name.lower().endswith(allowed_extensions):
            return Response(
                {"error": "Invalid file type. Only .csv, .xls, .xlsx allowed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        log = BulkUploadLog.objects.create(
            file_name=file.name,
            status=BulkUploadLog.StatusChoices.IN_PROGRESS
        )

        try:
            UserDepartmentBulkUploadService.process_department_file(
                file=file,
                upload_log=log,
                admin_user= user
            )
         
            log.refresh_from_db()

            if log.failure_count > 0:
                return Response(
                    {
                        "error": "Upload failed due to invalid data in file.",
                        "details": {
                            "total_records": log.total_records,
                            "success_count": log.success_count,
                            "failure_count": log.failure_count,
                            "message": "Some rows have missing data, invalid format, or duplicates. Download error file for details."
                        },
                        "upload_id": str(log.upload_id)
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(
                {
                    "message": "Tenants uploaded successfully.",
                    "upload_id": str(log.upload_id)
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            log.status = BulkUploadLog.StatusChoices.FAILED
            log.error_details = {"error": str(e)}
            log.save()

            return Response(
                {"error": "Bulk upload failed.", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, upload_id):
        try:
            log = BulkUploadLog.objects.get(upload_id=upload_id)

            if not log.error_file_path:
                return Response(
                    {"error": "No error file available."},
                    status=status.HTTP_404_NOT_FOUND
                )

            return FileResponse(open(log.error_file_path, "rb"))

        except BulkUploadLog.DoesNotExist:
            return Response(
                {"error": "Invalid upload_id."},
                status=status.HTTP_404_NOT_FOUND
            )