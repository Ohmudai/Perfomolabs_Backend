import os
import csv
import io
import jwt
from datetime import datetime

from django.conf import settings
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import openpyxl

from apps.client_user.models import SizeGroupMas
from core.models import AdminUser
from core.models import User


class SizeGroupBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    ALLOWED_EXTENSIONS = (".csv", ".xls", ".xlsx")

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
        if value is None:
            return None

        value = str(value).strip().lower()

        if value in ["true", "1", "yes"]:
            return 1
        if value in ["false", "0", "no"]:
            return 0

        return None

    def _read_file(self, file):
        ext = os.path.splitext(file.name)[1].lower()

        if ext not in self.ALLOWED_EXTENSIONS:
            raise ValueError("Invalid file type")

        data = []

        if ext == ".csv":
            decoded = file.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(decoded))
            for row in reader:
                data.append({k.strip().lower(): v for k, v in row.items()})

        else:
            wb = openpyxl.load_workbook(file)
            sheet = wb.active

            headers = [str(cell.value).strip().lower() for cell in sheet[1]]

            for row in sheet.iter_rows(min_row=2, values_only=True):
                data.append(dict(zip(headers, row)))

        return data

    def _save_error_file(self, errors, file_name):
        folder = os.path.join(settings.BASE_DIR, "bulkUploadError")
        os.makedirs(folder, exist_ok=True)

        filename = f"sizegroup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(folder, filename)

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "row", "error", "name", "error_data", "time", "bulk_file_name"
            ])

            for e in errors:
                writer.writerow([
                    e["row"],
                    e["error"],
                    e["name"],
                    e["error_data"],
                    e["time"],
                    file_name
                ])

    def post(self, request):
        file = request.FILES.get("file")

        if not file:
            return Response({"error": "File is required"}, status=400)

        try:
            rows = self._read_file(file)
        except Exception as e:
            errors = [{
                "row": 0,
                "error": str(e),
                "name": "",
                "error_data": "",
                "time": datetime.now().isoformat()
            }]
            self._save_error_file(errors, file.name)
            return Response({"error": str(e)}, status=400)

        required_headers = {"name", "size_id", "status"}
        if rows and not required_headers.issubset(set(rows[0].keys())):
            errors = [{
                "row": 0,
                "error": "Invalid header. Required headers: name, size_id, status",
                "name": "",
                "error_data": "",
                "time": datetime.now().isoformat()
            }]
            self._save_error_file(errors, file.name)
            return Response({"error": "Invalid header. Required headers: name, size_id, status"}, status=400)

        user_email, err = self._get_request_user(request)
        if err:
            return Response({"error": err}, status=401)

        success = 0
        errors = []

        for i, row in enumerate(rows, start=1):
            try:
                name = str(row.get("name", "")).strip()
                size_id = str(row.get("size_id", "")).strip()
                status_val = self._parse_status(row.get("status"))

                # Validation
                if not name:
                    raise ValueError("Name is required")
                if not size_id:
                    raise ValueError("Size ID is required")
                if not size_id.isdigit():
                    raise ValueError("Size ID must be numeric")
                if status_val is None:
                    raise ValueError("Invalid status")

                existing = SizeGroupMas.objects.filter(
                    Q(name__iexact=name) | Q(size_id__iexact=size_id)
                ).first()

                if not existing:
                    now = timezone.now()

                    SizeGroupMas.objects.create(
                        name=name,
                        size_id=size_id,
                        status=status_val,
                        created_time=now,
                        updated_time=now,
                        created_by=user_email,
                        updated_by=user_email,
                    )

                else:
                    if existing.status == 1:
                        raise ValueError("Size group already exists")

                    existing.name = name
                    existing.size_id = size_id
                    existing.status = status_val
                    existing.updated_time = timezone.now()
                    existing.updated_by = user_email
                    existing.save()

                success += 1

            except Exception as e:
                errors.append({
                    "row": i,
                    "error": str(e),
                    "name": row.get("name"),
                    "error_data": str(row),
                    "time": datetime.now().isoformat()
                })

        if errors:
            self._save_error_file(errors, file.name)

        return Response({
            "total": len(rows),
            "success": success,
            "failed": len(errors),
            "errors": errors
        })

    def get(self, request):
        objs = SizeGroupMas.objects.all().order_by("-id")

        data = []
        for o in objs:
            data.append({
                "id": o.id,
                "name": o.name,
                "size_id": o.size_id,
                "status": True if o.status else False,
                "created_time": o.created_time,
                "updated_time": o.updated_time,
                "created_by": o.created_by,
                "updated_by": o.updated_by,
            })

        return Response({
            "count": len(data),
            "data": data
        })

    def put(self, request):
        obj_id = request.data.get("id")

        if not obj_id:
            return Response({"error": "ID is required"}, status=400)

        user_email, err = self._get_request_user(request)
        if err:
            return Response({"error": err}, status=401)

        obj = SizeGroupMas.objects.filter(id=obj_id).first()
        if not obj:
            return Response({"error": "Record not found"}, status=404)

        if "name" in request.data:
            obj.name = str(request.data["name"]).strip()

        if "size_id" in request.data:
            obj.size_id = str(request.data["size_id"]).strip()

        if "status" in request.data:
            status_val = self._parse_status(request.data.get("status"))
            if status_val is None:
                return Response({"error": "Invalid status"}, status=400)
            obj.status = status_val

        obj.updated_time = timezone.now()
        obj.updated_by = user_email
        obj.save()

        return Response({"message": "Updated successfully"})