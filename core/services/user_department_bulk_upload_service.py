import pandas as pd
import os
from django.db import transaction
from django.conf import settings
from datetime import datetime
from django.db import models
from core.models import BulkUploadLog, Company, Tenant, Department, User


class UserDepartmentBulkUploadService:

    @classmethod
    def process_department_file(cls, file, upload_log, admin_user):
        failed_rows = []
        departments_to_create = []
        departments_to_update = []

        try:
            if file.name.endswith(".csv"):
                df = pd.read_csv(file)
            else:
                df = pd.read_excel(file)

            df.columns = [
                col.strip().lower().replace(" ", "_") for col in df.columns
            ]

            expected_fields = [
                "tenant_name", "company_name", "department_name", 
                "department_code", "manager_name", "description", 
                "cost_center_code"
            ]

            missing_fields = [field for field in expected_fields if field not in df.columns]
            if missing_fields:
                raise Exception(f"Missing required columns: {', '.join(missing_fields)}")

            total_records = len(df)
            success_count = 0

            tenant_cache = {}
            manager_cache = {}
            existing_departments = {}

            company = admin_user.company
            if not company:
                raise Exception("Admin user has no company assigned")

            for index, row in df.iterrows():
                row_data = row.to_dict()
                
                try:
                    tenant_name = str(row.get("tenant_name", ""))
                    company_name = str(row.get("company_name", ""))
                    department_name = str(row.get("department_name", ""))
                    department_code = str(row.get("department_code", "")) if pd.notna(row.get("department_code")) else ""
                    manager_name = str(row.get("manager_name", ""))if pd.notna(row.get("manager_name")) else ""
                    description = str(row.get("description", "")) if pd.notna(row.get("description")) else ""
                    cost_center_code = str(row.get("cost_center_code", "")) if pd.notna(row.get("cost_center_code")) else ""

                    if company_name != admin_user.company.name:
                        raise Exception(f"Invalid company. You can only upload data for '{admin_user.company.name}'")
                    
                    if not tenant_name or tenant_name.lower() == "nan":
                        raise Exception("Tenant name is required")
                    
                    if not department_name or department_name.lower() == "nan":
                        raise Exception("Department name is required")

                    tenant = cls._get_tenant(tenant_name, tenant_cache)

                    manager = None
                    if manager_name:
                        manager = cls._get_manager(manager_name, manager_cache, tenant)
                        if not manager:
                            raise Exception(f"Manager '{manager_name}' not found in tenant '{tenant_name}'")

                    department_key = f"{tenant.id}_{company.id}_{department_name}"
                    
                    if department_key in existing_departments:
                        department = existing_departments[department_key]
                        department.department_code = department_code
                        department.manager = manager
                        department.description = description
                        department.cost_center_code = cost_center_code
                        departments_to_update.append(department)
                    else:
                        existing_dept = Department.objects.filter(
                            name=department_name,
                            company=company,
                            tenant=tenant
                        ).first()
                        
                        if existing_dept:
                            existing_dept.department_code = department_code
                            existing_dept.manager = manager
                            existing_dept.description = description
                            existing_dept.cost_center_code = cost_center_code
                            departments_to_update.append(existing_dept)
                            existing_departments[department_key] = existing_dept
                        else:
                            department = Department(
                                name=department_name,
                                department_code=department_code,
                                company=company,
                                tenant=tenant,
                                manager=manager,
                                description=description,
                                cost_center_code=cost_center_code
                            )
                            departments_to_create.append(department)
                            existing_departments[department_key] = department

                    success_count += 1

                except Exception as e:
                    row_data["error"] = str(e)
                    failed_rows.append(row_data)

            with transaction.atomic():
                if departments_to_create:
                    Department.objects.bulk_create(departments_to_create, batch_size=100)
                
                if departments_to_update:
                    for department in departments_to_update:
                        department.save(update_fields=['department_code', 'manager', 'description', 'cost_center_code'])

            error_file_path = None
            if failed_rows:
                error_dir = os.path.join(settings.MEDIA_ROOT, "bulkuploaderror")
                os.makedirs(error_dir, exist_ok=True)

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                error_file_path = os.path.join(
                    error_dir,
                    f"department_upload_errors_{upload_log.upload_id}_{timestamp}.csv"
                )

                pd.DataFrame(failed_rows).to_csv(error_file_path, index=False)

            upload_log.total_records = total_records
            upload_log.success_count = success_count
            upload_log.failure_count = len(failed_rows)
            upload_log.processed_records = total_records
            upload_log.error_file_path = error_file_path

            if failed_rows:
                upload_log.status = BulkUploadLog.StatusChoices.FAILED
            else:
                upload_log.status = BulkUploadLog.StatusChoices.COMPLETED

            upload_log.save()
            
            return {
                "total": total_records,
                "success": success_count,
                "failed": len(failed_rows),
                "created": len(departments_to_create),
                "updated": len(departments_to_update),
                "error_file": error_file_path
            }

        except Exception as e:
            upload_log.status = BulkUploadLog.StatusChoices.FAILED
            upload_log.error_details = {"error": str(e)}
            upload_log.save()
            raise

    @staticmethod
    def _get_tenant(tenant_name, cache):
        tenant_name = tenant_name.strip()
        
        if tenant_name:
            tenant = Tenant.objects.filter(name__iexact=tenant_name).first()
            if not tenant:
                raise ValueError(f"Tenant '{tenant_name}' not found")
            cache[tenant_name] = tenant
        
        return cache[tenant_name]

    @staticmethod
    def _get_manager(manager_name, cache, tenant):
        manager_name = manager_name.strip()
        cache_key = f"{tenant.id}_{manager_name}"
        
        if cache_key not in cache:
            manager = User.objects.filter(
                tenant=tenant,
                is_active=True
            ).filter(
                models.Q(username__iexact=manager_name) | 
                models.Q(email__iexact=manager_name) |
                models.Q(first_name__iexact=manager_name, last_name__iexact=manager_name)
            ).first()
            
            cache[cache_key] = manager
        
        return cache[cache_key]