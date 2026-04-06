from django.core.management.base import BaseCommand
from core.models.user.user_role_master import UserRoleMaster
from core.models.admin.admin_role_master import AdminRoleMaster

class Command(BaseCommand):
    help = "Seed default roles in user_role_master and admin_role_master"

    def handle(self, *args, **kwargs):
        roles = [
            {
                "role_code": "USER",
                "role_name": "Normal User",
                "description": "Standard factory/client user",
                "module_permissions": {"read_only": True},
                "feature_permissions": {},
                "is_system_role": False,
                "is_default": True,
                "hierarchy_level": 1,
            },
            {
                "role_code": "MANAGER",
                "role_name": "Manager",
                "description": "Manager with elevated permissions",
                "module_permissions": {"manage_team": True},
                "feature_permissions": {},
                "is_system_role": False,
                "is_default": False,
                "hierarchy_level": 5,
            },
            {
                "role_code": "ADMIN",
                "role_name": "Administrator",
                "description": "Admin user with full access to modules",
                "module_permissions": {"full_access": True},
                "feature_permissions": {},
                "is_system_role": False,
                "is_default": False,
                "hierarchy_level": 8,
            },
            {
                "role_code": "SUPER_ADMIN",
                "role_name": "Super Admin",
                "description": "System Super Admin",
                "module_permissions": {"all_access": True},
                "feature_permissions": {},
                "is_system_role": True,
                "is_default": False,
                "hierarchy_level": 10,
            },
        ]

        for role in roles:
            # Seed UserRoleMaster
            obj_user, created_user = UserRoleMaster.objects.get_or_create(
                role_code=role["role_code"],
                defaults=role,
            )
            if created_user:
                self.stdout.write(self.style.SUCCESS(f"[UserRoleMaster] Role created: {role['role_name']}"))
            else:
                self.stdout.write(self.style.WARNING(f"[UserRoleMaster] Role already exists: {role['role_name']}"))

            # Seed AdminRoleMaster
            obj_admin, created_admin = AdminRoleMaster.objects.get_or_create(
                role_code=role["role_code"],
                defaults={
                    "role_name": role["role_name"],
                    "description": role["description"],
                    "permissions": role["module_permissions"],  # you can adjust mapping
                    "is_system_role": role["is_system_role"],
                    "is_default": role["is_default"],
                    "level": role["hierarchy_level"],
                },
            )
            if created_admin:
                self.stdout.write(self.style.SUCCESS(f"[AdminRoleMaster] Role created: {role['role_name']}"))
            else:
                self.stdout.write(self.style.WARNING(f"[AdminRoleMaster] Role already exists: {role['role_name']}"))

        self.stdout.write(self.style.SUCCESS("All roles seeded successfully in both tables."))