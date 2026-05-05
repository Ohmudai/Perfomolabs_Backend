from django.core.management.base import BaseCommand
from core.models.tenant import Tenant
from core.models.role import Role

class Command(BaseCommand):
    help = "Seed default roles for each tenant"

    def handle(self, *args, **kwargs):
        roles_to_create = [
            {"name": "SUPER_ADMIN", "slug": "super_admin", "permissions": {"all_access": True}, "is_system_role": True},
            {"name": "ADMIN", "slug": "admin", "permissions": {"manage_users": True}, "is_system_role": True},
            {"name": "USER", "slug": "user", "permissions": {"read_only": True}, "is_system_role": False},
        ]

        tenants = Tenant.objects.all()
        if not tenants:
            self.stdout.write(self.style.ERROR("No tenants found. Please seed tenants first."))
            return

        for tenant in tenants:
            for role_data in roles_to_create:
                role, created = Role.objects.get_or_create(
                    tenant=tenant,
                    slug=role_data["slug"],
                    defaults={
                        "name": role_data["name"],
                        "permissions": role_data["permissions"],
                        "is_system_role": role_data["is_system_role"],
                        "description": f"{role_data['name']} role for {tenant.name}",
                    },
                )
                if created:
                    self.stdout.write(f"Role '{role.name}' created for tenant '{tenant.name}'")
                else:
                    self.stdout.write(f"Role '{role.name}' already exists for tenant '{tenant.name}'")

        self.stdout.write(self.style.SUCCESS("Roles seeded successfully."))