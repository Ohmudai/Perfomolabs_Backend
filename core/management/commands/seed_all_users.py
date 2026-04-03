import bcrypt
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models.admin.admin_users import AdminUser
from core.models.admin.admin_role_master import AdminRoleMaster
from core.models.user.users import User
from core.models.user.user_role_master import UserRoleMaster
from core.models.user.user_status_master import UserStatusMaster

class Command(BaseCommand):
    help = "Seed admin_users and default user table"

    def handle(self, *args, **kwargs):
        # --- Normal Admin ---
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
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Normal Admin '{admin_email}' seeded."))

        # --- Super Admin ---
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

        # --- Normal User ---
        user_email = "developer@gmail.com"
        user_password = "User@123"

        hashed_user_password = bcrypt.hashpw(
            user_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        user_role = UserRoleMaster.objects.filter(role_code="USER").first()
        if not user_role:
            self.stdout.write(self.style.ERROR("USER role not found."))
            return

        active_status = UserStatusMaster.objects.filter(status_code="ACTIVE").first()
        if not active_status:
            self.stdout.write(self.style.ERROR("ACTIVE status not found."))
            return

        User.objects.update_or_create(
            email=user_email,
            defaults={
                "password_hash": hashed_user_password,
                "role": None,               # Assign None if using separate Role table
                "status_id": active_status.status_id,
                "is_active": True,
                "failed_login_attempts": 0,
                "locked_until": None,
                "created_at": timezone.now()
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Normal User '{user_email}' seeded."))

        self.stdout.write(self.style.SUCCESS("All users seeded successfully."))