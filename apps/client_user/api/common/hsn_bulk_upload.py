import os
import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation

import openpyxl
import jwt

from django.conf import settings
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.models import AdminUser, User
from apps.client_user.models import HsnMas


class HsnBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    ALLOWED_EXTENSIONS = (".csv", ".xls", ".xlsx")

    # ---------------- AUTH ----------------
    def _get_request_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, "Authorization header missing"

        try:
            token = auth_header.split()[-1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            if payload.get("admin_user_id"):
                admin = AdminUser.objects.filter(
                    admin_user_id=payload["admin_user_id"]
                ).first()
                if not admin or not admin.email:
                    return None, "Invalid admin"
                return admin.email, None

            if payload.get("user_id"):
                user = User.objects.filter(
                    user_id=payload["user_id"]
                ).first()
                if not user or not user.email:
                    return None, "Invalid user"
                return user.email, None

            return None, "Invalid token"

        except Exception as e:
            return None, str(e)

    # ---------------- STATUS ----------------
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

        except Exception as e:
            raise Exception(f"File reading failed: {str(e)}")

        return data

    # ---------------- ERROR FILE ----------------
    def _save_error_file(self, errors):
        try:
            folder = os.path.join(settings.BASE_DIR, "bulkUploadError")
            os.makedirs(folder, exist_ok=True)

            filename = f"hsn_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            path = os.path.join(folder, filename)

            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["row_number", "error"])
                for err in errors:
                    writer.writerow([err["row"], err["error"]])

        except Exception as e:
            print("Error saving error file:", str(e))

    # ---------------- POST ----------------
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

            headers = list(rows[0].keys())
            expected = [
                "name", "hsn_code",
                "igst_perc", "cgst_perc", "sgst_perc",
                "status", "session_id"
            ]

            if not all(col in headers for col in expected):
                return Response({"error": "Invalid file header"}, status=400)

            user_email, err = self._get_request_user(request)
            if err:
                return Response({"error": err}, status=401)

            now = timezone.now()
            success = 0
            errors = []

            for i, row in enumerate(rows, start=1):
                try:
                    name = str(row.get("name", "")).strip()
                    hsn_code = str(row.get("hsn_code", "")).strip()
                    session_id = str(row.get("session_id", "")).strip()

                    if not all([name, hsn_code, session_id]):
                        raise Exception("Missing required fields")

                    try:
                        igst = Decimal(row.get("igst_perc"))
                        cgst = Decimal(row.get("cgst_perc"))
                        sgst = Decimal(row.get("sgst_perc"))
                    except (InvalidOperation, TypeError):
                        raise Exception("Invalid GST percentage")

                    status_val = self._parse_status(row.get("status"))
                    if status_val is None:
                        raise Exception("Invalid status")

                    obj = HsnMas.objects.filter(
                        Q(hsn_code__iexact=hsn_code) | Q(name__iexact=name)
                    ).first()

                    if obj:
                        # UPDATE
                        obj.name = name
                        obj.hsn_code = hsn_code
                        obj.igst_perc = igst
                        obj.cgst_perc = cgst
                        obj.sgst_perc = sgst
                        obj.status = status_val
                        obj.session_id = session_id
                        obj.updated_time = now
                        obj.updated_by = user_email
                        obj.save()
                    else:
                        # CREATE
                        HsnMas.objects.create(
                            name=name,
                            hsn_code=hsn_code,
                            igst_perc=igst,
                            cgst_perc=cgst,
                            sgst_perc=sgst,
                            status=status_val,
                            session_id=session_id,
                            created_time=now,
                            updated_time=now,
                            created_by=user_email,
                            updated_by=user_email,
                        )

                    success += 1

                except Exception as e:
                    errors.append({"row": i, "error": str(e)})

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
        objs = HsnMas.objects.all().order_by("-id")

        data = []
        for o in objs:
            data.append({
                "id": o.id,
                "name": o.name,
                "hsn_code": o.hsn_code,
                "igst_perc": o.igst_perc,
                "cgst_perc": o.cgst_perc,
                "sgst_perc": o.sgst_perc,
                "status": o.status,
                "session_id": o.session_id,
                "created_time": o.created_time,
                "updated_time": o.updated_time,
                "created_by": o.created_by,
                "updated_by": o.updated_by,
            })

        return Response({"count": len(data), "data": data})

    # ---------------- PUT ----------------
    def put(self, request):
        user_email, err = self._get_request_user(request)
        if err:
            return Response({"error": err}, status=401)

        obj_id = request.data.get("id")
        if not obj_id:
            return Response({"error": "id required"}, status=400)

        obj = HsnMas.objects.filter(id=obj_id).first()
        if not obj:
            return Response({"error": "Not found"}, status=404)

        for field in ["name", "hsn_code", "session_id"]:
            if field in request.data:
                setattr(obj, field, str(request.data[field]).strip())

        for field in ["igst_perc", "cgst_perc", "sgst_perc"]:
            if field in request.data:
                try:
                    setattr(obj, field, Decimal(request.data[field]))
                except:
                    return Response({"error": f"Invalid {field}"}, status=400)

        if "status" in request.data:
            status_val = self._parse_status(request.data["status"])
            if status_val is None:
                return Response({"error": "Invalid status"}, status=400)
            obj.status = status_val

        obj.updated_time = timezone.now()
        obj.updated_by = user_email
        obj.save()

        return Response({"message": "Updated successfully"})