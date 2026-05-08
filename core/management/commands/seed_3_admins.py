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
        super_username = "karthik.performolabs"
        super_password = "Karthik@123"
        super_email = "Karthik.A@performolabs.com"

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

        super_username_1 = "chandru.performolabs"
        super_password_1 = "Chandru@123"
        super_email_1 = "chandru.bs@performolabs.com"

        hashed_super_password_1 = bcrypt.hashpw(
            super_password_1.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        super_admin_role_1 = AdminRoleMaster.objects.filter(role_code="SUPER_ADMIN").first()
        if not super_admin_role_1:
            self.stdout.write(self.style.ERROR("SUPER_ADMIN role not found."))
            return

        AdminUser.objects.update_or_create(
            username=super_username_1,
            defaults={
                "email": super_email_1,
                "password_hash": hashed_super_password_1,
                "full_name": "Super Admin",
                "role_id": super_admin_role.role_id,
                "is_active": True,
                "is_super_admin": True,
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Super Admin 1'{super_email}' seeded."))
        
        super_username_2 = "ujjawal.performolabs"
        super_password_2 = "Ujjawal@123"
        super_email_2 = "ujjawal@performolabs.com"

        hashed_super_password_2 = bcrypt.hashpw(
            super_password_2.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        super_admin_role_2 = AdminRoleMaster.objects.filter(role_code="SUPER_ADMIN").first()
        if not super_admin_role_2:
            self.stdout.write(self.style.ERROR("SUPER_ADMIN role not found."))
            return

        AdminUser.objects.update_or_create(
            username=super_username_2,
            defaults={
                "email": super_email_2,
                "password_hash": hashed_super_password_2,
                "full_name": "Super Admin",
                "role_id": super_admin_role.role_id,
                "is_active": True,
                "is_super_admin": True,
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Super Admin 2'{super_email}' seeded."))

        self.stdout.write(self.style.SUCCESS("All users seeded successfully."))