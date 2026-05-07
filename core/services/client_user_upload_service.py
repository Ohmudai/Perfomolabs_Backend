import os
import re
from datetime import datetime
import pandas as pd

from django.db import transaction
from core.models import User, Company, Department, Role, BulkUploadLog, Tenant
from core.services.password_service import PasswordService


class UserBulkUploadService:

    EXPECTED_HEADERS = [
        "username", "email", "first_name", "last_name",
        "phone_number", "designation", "employee_id",
        "company_name", "department_name"
    ]

    MAX_RECORDS = 1000

    @classmethod
    def process_file(cls, file, upload_log, admin_user):

        df = cls._read_file(file)
        df.columns = [col.strip().lower() for col in df.columns]

        cls._validate_headers(df)
        cls._validate_empty_rows(df)
        cls._validate_record_limit(df)

        role = Role.objects.filter(name="User").first()
        if not role:
            raise Exception("Default USER role not configured")

        role_id = role.id

        upload_log.total_records = len(df)
        upload_log.save()

        emails = [str(row.get("email", "")).strip().lower() for row in df.to_dict("records")]

        existing_emails = set(
            User.objects.filter(email__in=emails, deleted_at__isnull=True,  tenant_id=admin_user.tenant_id )
            .values_list("email", flat=True)
        )

        users_to_create = []
        failed_rows = []
        new_user_emails = []
        restored_user_emails = []

        company_cache = {}
        department_cache = {}

        for row in df.to_dict("records"):
            try:
                data = cls._clean_row(row)
                cls._validate_row_data(data)

                email = data["email"]

                soft_deleted_user = User.objects.filter(
                    email=email,
                    deleted_at__isnull=False,
                    tenant_id=admin_user.tenant_id
                ).first()
                if not admin_user.company or data["company_name"] != admin_user.company.name:
                    raise Exception("You are not allowed to upload for another company")
                company = cls._get_company(data["company_name"], company_cache)
                tenant= admin_user.tenant_id
                department = cls._get_department(data["department_name"], company, tenant, department_cache)

                if soft_deleted_user:
                    soft_deleted_user.deleted_at = None
                    soft_deleted_user.is_active = True
                    soft_deleted_user.username = data["username"]
                    soft_deleted_user.first_name = data["first_name"]
                    soft_deleted_user.last_name = data["last_name"]
                    soft_deleted_user.phone_number = data["phone_number"]
                    soft_deleted_user.designation = data["designation"]
                    soft_deleted_user.employee_id = data["employee_id"]
                    soft_deleted_user.company_id = company.id
                    soft_deleted_user.department_id = department.id
                    soft_deleted_user.tenant_id = admin_user.tenant_id 
                    soft_deleted_user.role_id = role_id
                    soft_deleted_user.save()

                    restored_user_emails.append(email)
                    upload_log.success_count += 1
                    upload_log.processed_records += 1
                    continue

                if email in existing_emails:
                    raise Exception("User with this email already exists")

                user = User(
                    username=data["username"],
                    email=email,
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    phone_number=data["phone_number"],
                    designation=data["designation"],
                    employee_id=data["employee_id"],
                    company_id=company.id,
                    department_id=department.id,
                    tenant_id=admin_user.tenant_id,
                    role_id=role_id,
                    is_active=True
                )

                users_to_create.append(user)
                new_user_emails.append(email)
                upload_log.success_count += 1

            except Exception as e:
                upload_log.failure_count += 1
                failed_rows.append({
                    "username": row.get("username"),
                    "email": row.get("email"),
                    "error_reason": str(e)
                })

            upload_log.processed_records += 1
            upload_log.save()

        if users_to_create:
            with transaction.atomic():
                User.objects.bulk_create(users_to_create, batch_size=100)

            all_emails = new_user_emails + restored_user_emails

            users = User.objects.filter(email__in=all_emails)

            for user in users:
                try:
                    PasswordService.request_reset("user", user.email, is_new_user=True)
                except Exception:
                    pass

        if failed_rows:
            upload_log.error_file_path = cls._generate_error_file(failed_rows)

        upload_log.status = "COMPLETED"
        upload_log.save()

    @staticmethod
    def _read_file(file):
        if file.name.endswith(".csv"):
            return pd.read_csv(file)
        return pd.read_excel(file)

    @classmethod
    def _clean_row(cls, row):
        data = {}
        for key in cls.EXPECTED_HEADERS:
            value = row.get(key, "")
            if pd.isna(value):
                value = ""
            value = str(value).strip()
            if key == "email":
                value = value.lower()
            data[key] = value
        return data

    @staticmethod
    def _validate_row_data(data):
        email = data.get("email", "").strip().lower()

        if not email:
            raise ValueError("Email is required")

        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            raise ValueError("Invalid email format")

        data["email"] = email

    @staticmethod
    def _get_company(company_name, cache):
        company_name = company_name.strip()

        if company_name not in cache:
            company = Company.objects.filter(name=company_name).first()
            if not company:
                raise ValueError(f"Company '{company_name}' not found")
            cache[company_name] = company

        return cache[company_name]
    @staticmethod
    def _get_tenant(tenant, cache):
        tenant_id = tenant.strip()

        if tenant_id not in cache:
            tenant = Tenant.objects.filter(id=tenant_id).first()
            if not tenant:
                raise ValueError(f"Tenant '{tenant_id}' not found")
            cache[tenant_id] = tenant

        return cache[tenant_id]
    @staticmethod
    def _get_department(department_name, company, tenant, cache):
        key = f"{company.id}_{department_name}"

        if key not in cache:
            department = Department.objects.filter(
                name=department_name,
                company=company,
                tenant = tenant
            ).first()

            if not department:
                raise ValueError(
                    f"Department '{department_name}' not found for company '{company.name}'"
                )

            cache[key] = department

        return cache[key]

    @staticmethod
    def _validate_headers(df):
        headers = [col.strip().lower() for col in df.columns]
        if headers != UserBulkUploadService.EXPECTED_HEADERS:
            raise ValueError("Invalid file headers")

    @staticmethod
    def _validate_empty_rows(df):
        if df.isnull().all(axis=1).any():
            raise ValueError("Empty rows found in file")

    @classmethod
    def _validate_record_limit(cls, df):
        if len(df) > cls.MAX_RECORDS:
            raise ValueError("Record limit exceeded")

    @staticmethod
    def _generate_error_file(failed_rows):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        directory = "bulkUploadError"
        os.makedirs(directory, exist_ok=True)

        file_path = os.path.join(directory, f"user_upload_errors_{timestamp}.csv")
        pd.DataFrame(failed_rows).to_csv(file_path, index=False)

        return file_path