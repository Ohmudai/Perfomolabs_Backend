import bcrypt
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models.admin.admin_users import AdminUser
from core.models.admin.admin_role_master import AdminRoleMaster
from core.models.user.users import User
from core.models.user.user_status_master import UserStatusMaster
from core.models.tenant import Tenant
from core.models.role import Role  # Make sure this is your tenant Role model

class Command(BaseCommand):
    help = "Seed Super Admin, Normal Admin, and Normal User"

    def handle(self, *args, **kwargs):
        # --------------------------
        # Super Admin
        # --------------------------
        super_username = "superadmin"
        super_password = "SuperAdmin@123"
        super_email = "superadmin@performolabs.com"

        hashed_super_password = bcrypt.hashpw(
            super_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        super_admin_role = AdminRoleMaster.objects.filter(role_code="SUPER_ADMIN").first()
        if not super_admin_role:
            self.stdout.write(self.style.ERROR("SUPER_ADMIN role not found."))
            return

        AdminUser.objects.update_or_create(
            username=super_username,
            defaults={
                "email": super_email,
                "password_hash": hashed_super_password,
                "full_name": "Super Admin",
                "role_id": super_admin_role.role_id,
                "is_active": True,
                "is_super_admin": True,
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Super Admin '{super_email}' seeded."))

        # --------------------------
        # Normal Admin
        # --------------------------
        admin_username = "admin"
        admin_password = "Admin@123"
        admin_email = "admin@performolabs.com"

        hashed_admin_password = bcrypt.hashpw(
            admin_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        normal_admin_role = AdminRoleMaster.objects.filter(role_code="ADMIN").first()
        if not normal_admin_role:
            self.stdout.write(self.style.ERROR("ADMIN role not found."))
            return

        AdminUser.objects.update_or_create(
            username=admin_username,
            defaults={
                "email": admin_email,
                "password_hash": hashed_admin_password,
                "full_name": "Normal Admin",
                "role_id": normal_admin_role.role_id,
                "is_active": True,
                "is_super_admin": False,
                # "tenant_id": 1,
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Normal Admin '{admin_email}' seeded."))

        
        # --------------------------
        # Normal User
        # --------------------------
        tenant = Tenant.objects.filter(subdomain="performolabs").first()
        if not tenant:
            self.stdout.write(self.style.ERROR("Tenant 'performolabs' not found."))
            return

        user_email = "developer@gmail.com"
        user_password = "User@123"

        hashed_user_password = bcrypt.hashpw(
            user_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        # Fetch tenant-specific Role
        user_role = Role.objects.filter(tenant=tenant, slug="USER").first()
        if not user_role:
            self.stdout.write(self.style.ERROR("USER role not found for tenant."))
            return

        active_status = UserStatusMaster.objects.filter(status_code="ACTIVE").first()
        if not active_status:
            self.stdout.write(self.style.ERROR("ACTIVE status not found."))
            return

        User.objects.update_or_create(
            email=user_email,
            defaults={
                "password_hash": hashed_user_password,
                "role": user_role,  
                "status_id": active_status.status_id,
                "is_active": True,
                "failed_login_attempts": 0,
                "locked_until": None,
                "created_at": timezone.now(),
                "tenant_id": 2
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Normal User '{user_email}' seeded."))



        # Normal Admin in User table (separate)
        admin_user_role = Role.objects.filter(tenant=tenant, slug="ADMIN").first()
        if not admin_user_role:
            self.stdout.write(self.style.ERROR("ADMIN role not found for tenant."))
        else:
            User.objects.update_or_create(
                email="admin@performolabs.com",
                defaults={
                    "password_hash": hashed_admin_password,
                    "role": admin_user_role,
                    "status_id": active_status.status_id,
                    "is_active": True,
                    "failed_login_attempts": 0,
                    "locked_until": None,
                    "created_at": timezone.now(),
                    "tenant_id": 2
                }
            )
            self.stdout.write(self.style.SUCCESS("Normal Admin 'admin@performolabs.com' seeded in User table."))

        test_user_email = "tester@gmail.com"
        test_user_password = "Test@123"

        hashed_test_user_password = bcrypt.hashpw(
            test_user_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        # Fetch tenant-specific Role
        user_role = Role.objects.filter(tenant=tenant, slug="USER").first()
        if not user_role:
            self.stdout.write(self.style.ERROR("USER role not found for tenant."))
            return

        active_status = UserStatusMaster.objects.filter(status_code="ACTIVE").first()
        if not active_status:
            self.stdout.write(self.style.ERROR("ACTIVE status not found."))
            return

        User.objects.update_or_create(
            email=test_user_email,
            defaults={
                "password_hash": hashed_test_user_password,
                "role": user_role,  
                "status_id": active_status.status_id,
                "is_active": True,
                "failed_login_attempts": 0,
                "locked_until": None,
                "created_at": timezone.now(),
                "tenant_id": 2
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Normal Test User '{test_user_email}' seeded."))

        self.stdout.write(self.style.SUCCESS("All users seeded successfully."))