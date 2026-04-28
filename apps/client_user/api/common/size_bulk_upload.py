import os
import csv
import io
from datetime import datetime

import openpyxl

from django.conf import settings
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.client_user.models.Common.size import SizeMas

import jwt
from core.models import AdminUser
from core.models import User


class SizeBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    allowed_extensions = (".csv", ".xls", ".xlsx")

    def _get_request_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, "Authorization header missing"

        try:
            parts = auth_header.strip().split()
            if len(parts) == 2:
                token = parts[1]
            elif len(parts) == 1:
                token = parts[0]
            else:
                return None, "Invalid Authorization format"

            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            # -------- ADMIN CHECK --------
            admin_id = payload.get("admin_user_id")
            if admin_id:
                admin = AdminUser.objects.filter(admin_user_id=admin_id).first()
                if not admin:
                    return None, "Admin user not found"

                if not admin.email:
                    return None, "Admin email not found"

                return {
                    "email": admin.email,
                    "type": "admin"
                }, None

            # -------- USER CHECK --------
            user_id = payload.get("user_id")
            if user_id:
                user = User.objects.filter(user_id=user_id).first()
                if not user:
                    return None, "User not found"

                if not user.email:
                    return None, "User email not found"

                return {
                    "email": user.email,
                    "type": "user"
                }, None

            return None, "Invalid token payload"

        except jwt.ExpiredSignatureError:
            return None, "Token expired"
        except jwt.InvalidTokenError:
            return None, "Invalid token"
        except Exception as e:
            return None, f"Authentication failed: {str(e)}"

    def _parse_status(self, value):
        if str(value).strip().lower() in ["true", "1", "yes"]:
            return 1
        if str(value).strip().lower() in ["false", "0", "no"]:
            return 0
        return None

    def _read_file(self, file):
        ext = os.path.splitext(file.name)[1].lower()
        data = []

        try:
            if ext == ".csv":
                decoded = file.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(decoded))
                for row in reader:
                    data.append({k.lower(): v for k, v in row.items()})

            elif ext in [".xls", ".xlsx"]:
                wb = openpyxl.load_workbook(file)
                sheet = wb.active

                headers = [str(cell.value).strip().lower() for cell in sheet[1]]

                for row in sheet.iter_rows(min_row=2, values_only=True):
                    row_data = dict(zip(headers, row))
                    data.append(row_data)

        except Exception as e:
            raise Exception(f"File reading failed: {str(e)}")

        return data

    def _save_error_file(self, errors):
        try:
            folder_path = os.path.join(settings.BASE_DIR, "bulkUploadError")
            os.makedirs(folder_path, exist_ok=True)

            filename = f"size_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            file_path = os.path.join(folder_path, filename)

            with open(file_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["row_number", "error"])

                for err in errors:
                    writer.writerow([err["row"], err["error"]])

        except Exception as e:
            print("Error saving error file:", str(e))

    def post(self, request):
        try:
            file = request.FILES.get("file")

            if not file:
                return Response(
                    {"error": "File is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not file.name.lower().endswith(self.allowed_extensions):
                return Response(
                    {"error": "Only .csv, .xls, .xlsx files are allowed"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            rows = self._read_file(file)

            if not rows:
                return Response(
                    {"error": "File is empty"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            headers = list(rows[0].keys())
            expected_columns = ["size_name", "status"]
            if not all(col in headers for col in expected_columns):
                return Response(
                    {"error": "Invalid file format for size bulk upload. Please ensure the Excel/CSV file contains 'size_name' and 'status' columns."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            now = timezone.now()

            request_user, error = self._get_request_user(request)

            if error:
                return Response(
                    {"error": error},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            user_email = request_user["email"]

            success_count = 0
            error_list = []

            for index, row in enumerate(rows, start=1):
                try:
                    name = str(row.get("size_name", "")).strip()
                    status_val = self._parse_status(row.get("status"))

                    if not name:
                        raise Exception("Name is required")

                    if status_val is None:
                        raise Exception("Invalid status value")

                    existing = SizeMas.objects.filter(name__iexact=name).first()

                    if existing:
                        if existing.status == 0:
                            existing.status = status_val
                            existing.updated_time = now
                            existing.updated_by = user_email
                            existing.save()
                        else:
                            raise Exception("Size already exists")
                    else:
                        SizeMas.objects.create(
                            name=name,
                            status=status_val,
                            created_time=now,
                            updated_time=now,
                            created_by=user_email,
                            updated_by=user_email
                        )

                    success_count += 1

                except Exception as row_error:
                    error_list.append({
                        "row": index,
                        "error": str(row_error)
                    })

            if error_list:
                self._save_error_file(error_list)

            return Response(
                {
                    "total_rows": len(rows),
                    "success_count": success_count,
                    "error_count": len(error_list),
                    "errors": error_list
                },
                status=status.HTTP_200_OK if success_count else status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            return Response(
                {"error": "Bulk upload failed", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request):
        try:
            request_user, error = self._get_request_user(request)

            if error:
                return Response(
                    {"error": error},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            sizes = SizeMas.objects.all().order_by("-id")

            data = []
            for obj in sizes:
                data.append({
                    "id": obj.id,
                    "name": obj.name,
                    "status": obj.status,
                    "created_time": obj.created_time,
                    "updated_time": obj.updated_time,
                    "created_by": obj.created_by,
                    "updated_by": obj.updated_by
                })

            return Response(
                {
                    "count": len(data),
                    "data": data
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {"error": "Failed to fetch data", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request):
        try:
            request_user, error = self._get_request_user(request)

            if error:
                return Response(
                    {"error": error},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            record_id = request.data.get("id")
            name = request.data.get("name")
            status_val = self._parse_status(request.data.get("status"))

            if not record_id:
                return Response(
                    {"error": "id is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            obj = SizeMas.objects.filter(id=record_id).first()

            if not obj:
                return Response(
                    {"error": "Record not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

            if name:
                obj.name = str(name).strip()

            if status_val is not None:
                obj.status = status_val

            obj.updated_time = timezone.now()
            obj.updated_by = request_user["email"]

            obj.save()

            return Response(
                {"message": "Updated successfully"},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {"error": "Update failed", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )