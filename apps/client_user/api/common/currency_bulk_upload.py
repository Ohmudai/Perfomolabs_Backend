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

from apps.client_user.models.Common.currency import CurrencyMas
import jwt
from core.models import AdminUser, User


class CurrencyBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    allowed_extensions = (".csv", ".xls", ".xlsx")

    def _get_request_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, "Authorization header missing"

        try:
            parts = auth_header.split(" ")
            if len(parts) != 2 or parts[0] != "Bearer":
                return None, "Invalid Authorization format"

            token = parts[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            admin_id = payload.get("admin_user_id")
            if admin_id:
                admin = AdminUser.objects.filter(admin_user_id=admin_id).first()
                if not admin or not admin.email:
                    return None, "Admin not found"
                return admin, None

            user_id = payload.get("user_id")
            if user_id:
                user = User.objects.filter(user_id=user_id).first()
                if not user or not user.email:
                    return None, "User not found"
                return user, None

            return None, "Invalid token"

        except Exception as e:
            return None, str(e)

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
                    data.append(dict(zip(headers, row)))

        except Exception as e:
            raise Exception(f"File reading failed: {str(e)}")

        return data

    def _save_error_file(self, errors):
        try:
            folder = os.path.join(settings.BASE_DIR, "bulkUploadError")
            os.makedirs(folder, exist_ok=True)

            filename = f"currency_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            path = os.path.join(folder, filename)

            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["row_number", "error"])

                for err in errors:
                    writer.writerow([err["row"], err["error"]])

        except Exception as e:
            print("Error saving file:", str(e))

    def post(self, request):
        try:
            file = request.FILES.get("file")

            if not file:
                return Response({"error": "File is required"}, status=400)

            if not file.name.lower().endswith(self.allowed_extensions):
                return Response({"error": "Invalid file type"}, status=400)

            rows = self._read_file(file)

            if not rows:
                return Response({"error": "File is empty"}, status=400)

            headers = list(rows[0].keys())
            if not all(col in headers for col in ["currency_name", "status"]):
                return Response({"error": "Invalid file format"}, status=400)

            now = timezone.now()
            user, error = self._get_request_user(request)

            if error:
                return Response({"error": error}, status=401)

            email = user.email
            success = 0
            errors = []

            for index, row in enumerate(rows, start=1):
                try:
                    name = str(row.get("currency_name", "")).strip()
                    status_val = self._parse_status(row.get("status"))

                    if not name:
                        raise Exception("Currency name required")

                    if status_val is None:
                        raise Exception("Invalid status")

                    existing = CurrencyMas.objects.filter(name__iexact=name).first()

                    if existing:
                        if existing.status == 0:
                            existing.status = status_val
                            existing.updated_time = now
                            existing.updated_by = email
                            existing.save()
                        else:
                            raise Exception("Currency already exists")
                    else:
                        CurrencyMas.objects.create(
                            name=name,
                            status=status_val,
                            created_time=now,
                            updated_time=now,
                            created_by=email,
                            updated_by=email
                        )

                    success += 1

                except Exception as e:
                    errors.append({"row": index, "error": str(e)})

            if errors:
                self._save_error_file(errors)

            return Response({
                "total_rows": len(rows),
                "success_count": success,
                "error_count": len(errors),
                "errors": errors
            })

        except Exception as e:
            return Response({"error": "Bulk upload failed", "details": str(e)}, status=500)

    def get(self, request):
        try:
            user, error = self._get_request_user(request)
            if error:
                return Response({"error": error}, status=401)

            data = CurrencyMas.objects.all().order_by("-id")

            return Response({
                "count": data.count(),
                "data": [{
                    "id": x.id,
                    "name": x.name,
                    "status": x.status,
                    "created_time": x.created_time,
                    "updated_time": x.updated_time,
                    "created_by": x.created_by,
                    "updated_by": x.updated_by
                } for x in data]
            })

        except Exception as e:
            return Response({"error": "Fetch failed", "details": str(e)}, status=500)

    def put(self, request):
        try:
            user, error = self._get_request_user(request)
            if error:
                return Response({"error": error}, status=401)

            obj = CurrencyMas.objects.filter(id=request.data.get("id")).first()

            if not obj:
                return Response({"error": "Record not found"}, status=404)

            if request.data.get("name"):
                obj.name = request.data.get("name")

            status_val = self._parse_status(request.data.get("status"))
            if status_val is not None:
                obj.status = status_val

            obj.updated_time = timezone.now()
            obj.updated_by = user.email
            obj.save()

            return Response({"message": "Updated successfully"})

        except Exception as e:
            return Response({"error": "Update failed", "details": str(e)}, status=500)