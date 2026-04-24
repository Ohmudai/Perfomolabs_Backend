import os
from datetime import datetime
import re
from core.models import User
import pandas as pd

from django.db import transaction, IntegrityError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from core.services.password_service import PasswordService
from core.models import BulkUploadLog, User, Company, Department, Role


class BulkUploadService:

    EXPECTED_HEADERS = [
        "username", "email", "first_name", "last_name",
        "phone_number", "designation", "employee_id",
        "company_name", "department_name"
    ]

    @classmethod
    def process_file(cls, file, upload_log, admin_user):

        df = cls._read_file(file)

        # Normalize headers FIRST (important)
        df.columns = [col.strip().lower() for col in df.columns]

        # Extract emails safely
        emails = [str(row.get("email", "")).strip().lower() for _, row in df.iterrows()]

        # Fetch existing emails (single query)
        existing_emails = set(
            User.objects.filter(email__in=emails, deleted_at__isnull=True)
            .values_list("email", flat=True)
        )

        upload_log.total_records = len(df)
        upload_log.save()

        # role = Role.objects.filter(name="USER").values("id").first()

        # if not role:
        #     raise Exception("Default USER role not configured")

        # role_id = role["id"]
        role_id = None

        users_to_create = []
        failed_rows = []
        new_user_emails = []
        restored_user_emails = []

        for _, row in df.iterrows():
            try:
                data = cls._clean_row(row)

                cls._validate_row_data(data)

               
                soft_deleted_user = User.objects.filter(
                    email=data["email"],
                    deleted_at__isnull=False
                ).first()

                if soft_deleted_user:
                    # Restore
                    soft_deleted_user.deleted_at = None
                    soft_deleted_user.is_active = True

                    # Update fields
                    soft_deleted_user.username = data["username"]
                    soft_deleted_user.first_name = data["first_name"]
                    soft_deleted_user.last_name = data["last_name"]
                    soft_deleted_user.phone_number = data["phone_number"]
                    soft_deleted_user.designation = data["designation"]
                    soft_deleted_user.employee_id = data["employee_id"]

                    company = Company.objects.filter(
                        name=data["company_name"]
                    ).values("id").first()

                    if not company:
                        raise Exception("Company not found")

                    department = Department.objects.filter(
                        name=data["department_name"],
                        company_id=company["id"]
                    ).values("id").first()

                    if not department:
                        raise Exception("Department not found")

                    soft_deleted_user.company_id = company["id"]
                    soft_deleted_user.department_id = department["id"]
                    soft_deleted_user.tenant_id = None
                    # soft_deleted_user.role_id = role_id
                    soft_deleted_user.role_id = None

                    soft_deleted_user.save()

                    restored_user_emails.append(data["email"])
                    upload_log.success_count += 1
                    upload_log.processed_records += 1

                    continue  

                # STEP 2: Check active duplicate
                if data["email"] in existing_emails:
                    raise Exception("User with this email already exists")

                # STEP 3: Normal user creation
                company = Company.objects.filter(
                    name=data["company_name"]
                ).values("id").first()

                if not company:
                    raise Exception("Company not found")

                department = Department.objects.filter(
                    name=data["department_name"],
                    company_id=company["id"]
                ).values("id").first()

                if not department:
                    raise Exception("Department not found")

                user = User(
                    username=data["username"],
                    email=data["email"],
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    phone_number=data["phone_number"],
                    designation=data["designation"],
                    employee_id=data["employee_id"],
                    company_id=company["id"],
                    department_id=department["id"],
                    tenant_id=None,
                    # role_id=role_id,
                    role_id=None,
                    is_active=True
                )

                users_to_create.append(user)
                new_user_emails.append(data["email"])
                upload_log.success_count += 1

            except Exception as e:
                print("ROW FAILED:", str(e))
                upload_log.failure_count += 1

                failed_rows.append({
                    "username": row.get("username"),
                    "email": row.get("email"),
                    "error_reason": str(e)
                })

            upload_log.processed_records += 1
            upload_log.save()

        # Bulk insert
        if users_to_create:
            with transaction.atomic():
                User.objects.bulk_create(users_to_create, batch_size=100)

            # Send password setup email
            try:
                all_emails = new_user_emails + restored_user_emails

                if all_emails:
                    users = User.objects.filter(email__in=all_emails)

                    for user in users:
                        try:
                            PasswordService.request_reset("user", user.email, is_new_user=True)
                        except Exception as e:
                            print(f"EMAIL FAILED for {user.email}: {str(e)}")

            except Exception as e:
                print("Error while sending emails:", str(e))

            # ERROR FILE

            if failed_rows:
                error_file_path = cls._generate_error_file(failed_rows)
                upload_log.error_file_path = error_file_path

            upload_log.status = "COMPLETED"
            upload_log.save()

    # ---------------- HELPERS ---------------- #

    @staticmethod
    def _read_file(file):
        if file.name.endswith(".csv"):
            return pd.read_csv(file)
        return pd.read_excel(file)

    @staticmethod
    def _clean_row(row):
        data = {}

        for key in BulkUploadService.EXPECTED_HEADERS:
            val = row.get(key)

            if pd.isna(val):
                val = ""

            val = str(val).strip()

            if key == "email":
                val = val.lower()

            data[key] = val

        return data

    # ---------------- CORE HELPERS ---------------- #

    @classmethod
    def _build_user_object(cls, row, admin_user, role, company_cache, department_cache):
        data = cls._extract_row_data(row)

        cls._validate_row_data(data)

        company = cls._get_company(data["company_name"], admin_user, company_cache)
        department = cls._get_department(data["department_name"], company, department_cache)

        return User(
            username=data["username"],
            email=data["email"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone_number=data["phone_number"],
            designation=data["designation"],
            employee_id=data["employee_id"],
            company=company,
            department=department,
            tenant=company.tenant,
            role_id=None,
            is_active=True
        )

    @staticmethod
    def _extract_row_data(row):
        data = {}

        for key in BulkUploadService.EXPECTED_HEADERS:
            value = row.get(key)

           
            if pd.isna(value):
                value = ""

            data[key] = str(value).strip()

        return data

    @staticmethod
    def _validate_row_data(data):
       
        email = str(data.get("email", "")).strip().lower()

        if not email:
            raise ValueError("Email is required")
        
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, email):
            raise ValueError(f"Invalid email format: {email}")
       
        # if User.objects.filter(email=email, deleted_at__isnull=True).exists():
        #     raise ValueError(f"Email already exists: {email}")
     
        data["email"] = email

    @staticmethod
    def _get_company(company_name, admin_user, cache):
        company_name = company_name.strip()

        if company_name not in cache:
            company = Company.objects.filter(
                name=company_name
            ).first()

            if not company:
                raise ValueError(f"Company '{company_name}' not found")

            cache[company_name] = company

        return cache[company_name]

    @staticmethod
    def _get_department(department_name, company, cache):
        key = f"{company.id}_{department_name}"

        if key not in cache:
            department = Department.objects.filter(
                name=department_name,
                company=company
            ).first()

            if not department:
                raise ValueError(
                    f"Department '{department_name}' not found for company '{company.name}'"
                )

            cache[key] = department

        return cache[key]

    @staticmethod
    def _bulk_insert(users):
        if not users:
            return

        try:
            with transaction.atomic():
                User.objects.bulk_create(users, batch_size=100)
        except IntegrityError as exc:
            raise Exception(f"Database error during bulk insert: {str(exc)}")

    @staticmethod
    def _format_failed_row(row, error):
        data = row.to_dict()
        data["error_reason"] = str(error)
        return data

    # ---------------- FILE & VALIDATION ---------------- #

    @staticmethod
    def _read_file(file):
        if file.name.endswith(".csv"):
            return pd.read_csv(file)
        return pd.read_excel(file)

    @classmethod
    def _validate_headers(cls, df):
        headers = [col.strip() for col in df.columns.tolist()]

        if headers != cls.EXPECTED_HEADERS:
            raise ValueError(
                f"Invalid headers. Expected {cls.EXPECTED_HEADERS}, got {headers}"
            )

    @staticmethod
    def _validate_empty_rows(df):
        empty_rows = df[df.isnull().all(axis=1)].index.tolist()

        if empty_rows:
            row_numbers = [i + 2 for i in empty_rows]
            raise ValueError(f"Empty rows found at: {row_numbers}")

    @classmethod
    def _validate_record_limit(cls, df):
        if len(df) > cls.MAX_RECORDS:
            raise ValueError(
                f"Maximum {cls.MAX_RECORDS} records allowed per upload"
            )

    @staticmethod
    def _get_default_role():
        role = Role.objects.filter(name="USER").defer('created_at', 'updated_at', 'deleted_at').first()
        if not role:
            raise Exception("Default USER role not configured")
        return role

    @staticmethod
    def _generate_error_file(failed_rows):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        directory = "bulkUploadError"
        os.makedirs(directory, exist_ok=True)

        file_path = os.path.join(directory, f"{timestamp}.csv")

        pd.DataFrame(failed_rows).to_csv(file_path, index=False)

        return file_path