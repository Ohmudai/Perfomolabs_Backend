from django.core.management.base import BaseCommand
from core.models.tenant import Tenant
from core.models.company import Company

class Command(BaseCommand):
    help = "Seed default companies for each tenant"

    def handle(self, *args, **kwargs):
        tenants = Tenant.objects.all()
        if not tenants:
            self.stdout.write(self.style.ERROR("No tenants found. Please seed tenants first."))
            return

        for tenant in tenants:
            # Example: you can add multiple companies per tenant
            companies_to_create = [
                {
                    "name": f"{tenant.name} Main Company",
                    "company_type": "Head Office",
                    "code": f"{tenant.name[:3].upper()}_HO",
                    "tax_id": None,
                    "registration_number": None,
                    "is_primary": True,
                    "address": f"123 {tenant.name} Street",
                    "phone": "1234567890",
                    "email": f"info@{tenant.name.lower()}.com",
                    "website": f"https://www.{tenant.name.lower()}.com",
                },
            ]

            for company_data in companies_to_create:
                company, created = Company.objects.get_or_create(
                    # tenant=tenant,
                    code=company_data["code"],
                    defaults=company_data,
                )
                if created:
                    self.stdout.write(f"Company '{company.name}' created for tenant '{tenant.name}'")
                else:
                    self.stdout.write(f"Company '{company.name}' already exists for tenant '{tenant.name}'")

        self.stdout.write(self.style.SUCCESS("Companies seeded successfully."))