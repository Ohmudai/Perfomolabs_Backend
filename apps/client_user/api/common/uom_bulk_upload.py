import os
import csv
import io
from datetime import datetime

import openpyxl
import jwt

from django.conf import settings
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.client_user.models.Common.uom import UomMas
from core.models import AdminUser, User


class UomBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    ALLOWED_EXTENSIONS = (".csv", ".xls", ".xlsx")

    # ---------------- AUTH ----------------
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

            # ADMIN
            admin_id = payload.get("admin_user_id")
            if admin_id:
                admin = AdminUser.objects.filter(admin_user_id=admin_id).first()
                if not admin:
                    return None, "Admin user not found"
                if not admin.email:
                    return None, "Admin email not found"
                return admin.email, None

            # USER
            user_id = payload.get("user_id")
            if user_id:
                user = User.objects.filter(user_id=user_id).first()
                if not user:
                    return None, "User not found"
                if not user.email:
                    return None, "User email not found"
                return user.email, None

            return None, "Invalid token payload"

        except jwt.ExpiredSignatureError:
            return None, "Token expired"
        except jwt.InvalidTokenError:
            return None, "Invalid token"
        except Exception as e:
            return None, f"Authentication failed: {str(e)}"

    # ---------------- STATUS PARSER ----------------
    def _parse_status(self, value):
        val = str(value).strip().lower()
        if val in ["true", "1", "yes"]:
            return True
        if val in ["false", "0", "no"]:
            return False
        return None

    # ---------------- FILE READ ----------------
    def _read_file(self, file):
        ext = os.path.splitext(file.name)[1].lower()
        data = []

        try:
            if ext == ".csv":
                decoded = file.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(decoded))
                for row in reader:
                    data.append({k.strip().lower(): v for k, v in row.items()})

            elif ext in [".xls", ".xlsx"]:
                wb = openpyxl.load_workbook(file)
                sheet = wb.active

                headers = [str(c.value).strip().lower() for c in sheet[1]]

                for row in sheet.iter_rows(min_row=2, values_only=True):
                    data.append(dict(zip(headers, row)))

            else:
                raise Exception("Unsupported file format")

        except Exception as e:
            raise Exception(f"File reading failed: {str(e)}")

        return data

    # ---------------- ERROR FILE ----------------
    def _save_error_file(self, errors):
        try:
            folder = os.path.join(settings.BASE_DIR, "bulkUploadError")
            os.makedirs(folder, exist_ok=True)

            filename = f"uom_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            path = os.path.join(folder, filename)

            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["row_number", "error"])
                for err in errors:
                    writer.writerow([err["row"], err["error"]])

        except Exception as e:
            print("Error saving error file:", str(e))

    # ---------------- POST (BULK UPLOAD) ----------------
    def post(self, request):
        try:
            file = request.FILES.get("file")

            if not file:
                return Response({"error": "File required"}, status=400)

            if not file.name.lower().endswith(self.ALLOWED_EXTENSIONS):
                return Response({"error": "Invalid file type"}, status=400)

            rows = self._read_file(file)

            if not rows:
                return Response({"error": "Empty file"}, status=400)

            # HEADER VALIDATION
            headers = list(rows[0].keys())
            expected_columns = ["name", "decimal", "is_active"]

            if not all(col in headers for col in expected_columns):
                self._save_error_file([{"row": 0, "error": "Invalid header format"}])
                return Response({
                    "error": "Invalid file format. Required: name, decimal, is_active"
                }, status=400)

            # AUTH
            user_email, err = self._get_request_user(request)
            if err:
                return Response({"error": err}, status=401)

            now = timezone.now()
            success = 0
            errors = []

            # PROCESS ROWS
            for i, row in enumerate(rows, start=1):
                try:
                    name = str(row.get("name", "")).strip()
                    decimal_val = row.get("decimal")
                    status_val = self._parse_status(row.get("is_active"))

                    # VALIDATIONS
                    if not name:
                        raise Exception("Name is required")

                    if decimal_val is None or str(decimal_val).strip() == "":
                        raise Exception("Decimal is required")

                    try:
                        decimal_val = int(decimal_val)
                    except:
                        raise Exception("Decimal must be integer")

                    if status_val is None:
                        raise Exception("Invalid is_active value")

                    # CHECK EXISTING
                    obj = UomMas.objects.filter(name__iexact=name).first()

                    if obj:
                        if obj.is_active:
                            raise Exception("UOM already exists")

                        # UPDATE
                        obj.name = name
                        obj.decimal = decimal_val
                        obj.is_active = status_val
                        obj.updated_time = now
                        obj.updated_by = user_email
                        obj.save()

                    else:
                        # CREATE
                        UomMas.objects.create(
                            name=name,
                            decimal=decimal_val,
                            is_active=status_val,
                            created_time=now,
                            updated_time=now,
                            created_by=user_email,
                            updated_by=user_email,
                        )

                    success += 1

                except Exception as e:
                    errors.append({"row": i, "error": str(e)})

            # SAVE ERRORS
            if errors:
                self._save_error_file(errors)

            return Response({
                "total_rows": len(rows),
                "success_count": success,
                "error_count": len(errors),
                "errors": errors
            })

        except Exception as e:
            return Response({
                "error": "Bulk upload failed",
                "details": str(e)
            }, status=500)

    # ---------------- GET ----------------
    def get(self, request):
        objs = UomMas.objects.all().order_by("-id")

        data = []
        for o in objs:
            data.append({
                "id": o.id,
                "name": o.name,
                "decimal": o.decimal,
                "is_active": o.is_active,
                "created_time": o.created_time,
                "updated_time": o.updated_time,
                "created_by": o.created_by,
                "updated_by": o.updated_by,
            })

        return Response({
            "count": len(data),
            "data": data
        })

    # ---------------- PUT ----------------
    def put(self, request):
        user_email, err = self._get_request_user(request)
        if err:
            return Response({"error": err}, status=401)

        obj_id = request.data.get("id")
        if not obj_id:
            return Response({"error": "id required"}, status=400)

        obj = UomMas.objects.filter(id=obj_id).first()
        if not obj:
            return Response({"error": "Not found"}, status=404)

        # UPDATE FIELDS
        if "name" in request.data:
            name = str(request.data["name"]).strip()
            if not name:
                return Response({"error": "Name cannot be empty"}, status=400)
            obj.name = name

        if "decimal" in request.data:
            try:
                obj.decimal = int(request.data["decimal"])
            except:
                return Response({"error": "Decimal must be integer"}, status=400)

        if "is_active" in request.data:
            status_val = self._parse_status(request.data["is_active"])
            if status_val is None:
                return Response({"error": "Invalid is_active"}, status=400)
            obj.is_active = status_val

        obj.updated_time = timezone.now()
        obj.updated_by = user_email
        obj.save()

        return Response({"message": "Updated successfully"})