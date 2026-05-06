import pandas as pd
import os
from django.db import transaction
from django.conf import settings
from datetime import datetime
from core.models import BulkUploadLog, Company, Tenant


class UserTenantBulkUploadService:

    @classmethod
    def process_tenant_file(cls, file, upload_log, admin_user):
        failed_rows = []
        tenants_to_create = []

        try:
            # Read file
            if file.name.endswith(".csv"):
                df = pd.read_csv(file)
            else:
                df = pd.read_excel(file)

            # Normalize headers
            df.columns = [
                col.strip().lower().replace(" ", "_") for col in df.columns
            ]

            required_fields = ["name", "company_name"]

            total_records = len(df)
            success_count = 0

            for index, row in df.iterrows():
                row_data = row.to_dict()

                try:
                    tenant_name = str(row.get("name", "")).strip()
                    company_name = str(row.get("company_name", "")).strip()
                    

                    if not tenant_name or tenant_name.lower() == "nan":
                        raise Exception("Missing tenant_name")

                    if not company_name or company_name.lower() == "nan":
                        raise Exception("Missing company_name")

                    # Validate company exists
                    company = Company.objects.filter(name__iexact=company_name).first()
                    if not company:
                        raise Exception(f"Company '{company_name}' not found")
                    
                    if not admin_user.company or company_name!= admin_user.company.name:
                        raise Exception("You are not allowed to upload for another company")
          
                    # Generate subdomain
                    base_subdomain = tenant_name.lower().replace(" ", "_")
                    subdomain = base_subdomain
                    counter = 1

                    max_attempts = 100
                    while Tenant.objects.filter(subdomain=subdomain).exists():
                        if counter > max_attempts:
                            raise Exception("Unable to generate unique subdomain")
                        subdomain = f"{base_subdomain}_{counter}"
                        counter += 1

                    tenants_to_create.append(
                        Tenant(
                            name=tenant_name,
                            subdomain=subdomain,
                            company=company 
                        )
                    )

                    success_count += 1

                except Exception as e:
                    row_data["error"] = str(e)
                    failed_rows.append(row_data)

            # Bulk create
            with transaction.atomic():
                Tenant.objects.bulk_create(tenants_to_create)

            # Save error file if needed
            error_file_path = None
            if failed_rows:
                error_dir = os.path.join(settings.MEDIA_ROOT, "bulkuploaderror")
                os.makedirs(error_dir, exist_ok=True)

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                error_file_path = os.path.join(
                    error_dir,
                    f"tenant_upload_errors_{upload_log.upload_id}_{timestamp}.csv"
                )

                pd.DataFrame(failed_rows).to_csv(error_file_path, index=False)

            # Update log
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

        except Exception as e:
            upload_log.status = BulkUploadLog.StatusChoices.FAILED
            upload_log.error_details = {"error": str(e)}
            upload_log.save()
            raise