import os
import csv
import io
from datetime import datetime

import openpyxl
import jwt

from django.conf import settings
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.client_user.models.Common.company import CompanyMas
from core.models import AdminUser, User


class CompanyBulkUploadAPI(APIView):
    authentication_classes = []
    permission_classes = []

    ALLOWED_EXTENSIONS = (".csv", ".xls", ".xlsx")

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

    def _parse_status(self, value):
        val = str(value).strip().lower()
        if val in ["true", "1", "yes"]:
            return 1
        if val in ["false", "0", "no"]:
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

    def _save_error_file(self, errors):
        try:
            folder = os.path.join(settings.BASE_DIR, "bulkUploadError")
            os.makedirs(folder, exist_ok=True)

            filename = f"company_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            path = os.path.join(folder, filename)

            with open(path, "w", newline="") as f:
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
                return Response({"error": "File required"}, status=400)

            if not file.name.lower().endswith(self.ALLOWED_EXTENSIONS):
                return Response({"error": "Invalid file type"}, status=400)

            rows = self._read_file(file)

            if not rows:
                return Response({"error": "Empty file"}, status=400)

            headers = list(rows[0].keys())
            expected_columns = ["name", "phone_no", "address1", "address2", "city", "state", "country", "gst_in", "status"]
            if not all(col in headers for col in expected_columns):
                return Response({"error": "Invalid file format. Required columns: name, phone_no, address1, address2, city, state, country, gst_in, status"}, status=400)

            user_email, err = self._get_request_user(request)
            if err:
                return Response({"error": err}, status=401)

            now = timezone.now()
            success = 0
            errors = []

            for i, row in enumerate(rows, start=1):
                try:
                    name = str(row.get("name", "")).strip()
                    phone = str(row.get("phone_no", "")).strip()
                    address1 = str(row.get("address1", "")).strip()
                    address2 = str(row.get("address2", "")).strip()
                    city = str(row.get("city", "")).strip()
                    state = str(row.get("state", "")).strip()
                    country = str(row.get("country", "")).strip()
                    pan = str(row.get("pan_no", "")).strip() or None
                    gst = str(row.get("gst_in", "")).strip()
                    status_val = self._parse_status(row.get("status"))

                    if not all([name, phone, address1, address2, city, state, country, gst]):
                        raise Exception("Missing required fields")

                    if status_val is None:
                        raise Exception("Invalid status")

                    obj = CompanyMas.objects.filter(
                        Q(name__iexact=name) | Q(gst_in__iexact=gst)
                    ).first()

                    if obj:
                        if obj.status == 1:
                            raise Exception("Company already exists")

                        # UPDATE
                        obj.name = name
                        obj.phone_no = phone
                        obj.address1 = address1
                        obj.address2 = address2
                        obj.city = city
                        obj.state = state
                        obj.country = country
                        obj.pan_no = pan
                        obj.gst_in = gst
                        obj.status = status_val
                        obj.updated_time = now
                        obj.updated_by = user_email
                        obj.save()

                    else:
                        # CREATE
                        CompanyMas.objects.create(
                            name=name,
                            phone_no=phone,
                            address1=address1,
                            address2=address2,
                            city=city,
                            state=state,
                            country=country,
                            pan_no=pan,
                            gst_in=gst,
                            status=status_val,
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
            return Response({"error": "Bulk upload failed", "details": str(e)}, status=500)

    def get(self, request):
        objs = CompanyMas.objects.all().order_by("-id")

        data = []
        for o in objs:
            data.append({
                "id": o.id,
                "name": o.name,
                "phone_no": o.phone_no,
                "city": o.city,
                "gst_in": o.gst_in,
                "status": True if o.status else False,
                "created_time": o.created_time,
                "updated_time": o.updated_time,
                "created_by": o.created_by,
                "updated_by": o.updated_by,
            })

        return Response({"count": len(data), "data": data})

    def put(self, request):
        user_email, err = self._get_request_user(request)
        if err:
            return Response({"error": err}, status=401)

        obj_id = request.data.get("id")
        if not obj_id:
            return Response({"error": "id required"}, status=400)

        obj = CompanyMas.objects.filter(id=obj_id).first()
        if not obj:
            return Response({"error": "Not found"}, status=404)

        for field in [
            "name", "phone_no", "address1", "address2",
            "city", "state", "country", "pan_no", "gst_in"
        ]:
            if field in request.data:
                setattr(obj, field, str(request.data[field]).strip())

        if "status" in request.data:
            status_val = self._parse_status(request.data["status"])
            if status_val is None:
                return Response({"error": "Invalid status"}, status=400)
            obj.status = status_val

        obj.updated_time = timezone.now()
        obj.updated_by = user_email
        obj.save()

        return Response({"message": "Updated successfully"})