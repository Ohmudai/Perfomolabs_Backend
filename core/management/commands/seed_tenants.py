from django.core.management.base import BaseCommand
from core.models.tenant import Tenant

class Command(BaseCommand):
    help = "Seed default tenants"

    def handle(self, *args, **kwargs):
        tenants = [
            {"name": "Performo Labs", "subdomain": "performolabs"},
            {"name": "Dev Tenant", "subdomain": "devtenant"},
        ]

        for t in tenants:
            tenant, created = Tenant.objects.get_or_create(
                subdomain=t["subdomain"],
                defaults={"name": t["name"]}
            )
            if created:
                self.stdout.write(f"Tenant created: {t['name']}")
            else:
                self.stdout.write(f"Tenant already exists: {t['name']}")

        self.stdout.write(self.style.SUCCESS("Tenants seeded successfully."))