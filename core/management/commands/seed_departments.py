from django.core.management.base import BaseCommand
from core.models.tenant import Tenant
from core.models.company import Company
from core.models.department import Department

class Command(BaseCommand):
    help = "Seed default departments for each company"

    def handle(self, *args, **kwargs):
        tenants = Tenant.objects.all()
        if not tenants:
            self.stdout.write(self.style.ERROR("No tenants found. Please seed tenants first."))
            return

        for tenant in tenants:
            companies = Company.objects.filter(tenant=tenant)
            if not companies.exists():
                self.stdout.write(self.style.WARNING(f"No companies found for tenant '{tenant.name}'. Skipping."))
                continue

            for company in companies:
                departments_to_create = [
                    {
                        "name": "HR Department",
                        "code": f"{company.code}_HR",
                        "cost_center_code": "CC_HR",
                        "description": "Handles human resources",
                        "is_active": True,
                    },
                    {
                        "name": "IT Department",
                        "code": f"{company.code}_IT",
                        "cost_center_code": "CC_IT",
                        "description": "Handles IT infrastructure and support",
                        "is_active": True,
                    },
                ]

                for dept_data in departments_to_create:
                    dept, created = Department.objects.get_or_create(
                        tenant=tenant,
                        company=company,
                        code=dept_data["code"],
                        defaults=dept_data
                    )
                    if created:
                        self.stdout.write(f"Department '{dept.name}' created for company '{company.name}'")
                    else:
                        self.stdout.write(f"Department '{dept.name}' already exists for company '{company.name}'")

        self.stdout.write(self.style.SUCCESS("Departments seeded successfully."))