import bcrypt
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models.user.user_status_master import UserStatusMaster
from core.models.user.user_role_master import UserRoleMaster
from core.models.admin.admin_role_master import AdminRoleMaster
from core.models.admin.admin_users import AdminUser


class Command(BaseCommand):
    help = "Seed initial authentication data"

    def handle(self, *args, **kwargs):

        self.stdout.write("Seeding initial data...")

        # ---------------------------
        # 1️⃣ Insert User Statuses
        # ---------------------------
        statuses = [
            (1, "PENDING", "Pending Activation", False, True, 1),
            (2, "ACTIVE", "Active", True, False, 2),
            (3, "INACTIVE", "Inactive", False, False, 3),
            (4, "SUSPENDED", "Suspended", False, True, 4),
            (5, "TERMINATED", "Terminated", False, False, 5),
        ]

        for status in statuses:
            UserStatusMaster.objects.get_or_create(
                status_id=status[0],
                defaults={
                    "status_code": status[1],
                    "status_name": status[2],
                    "allow_login": status[3],
                    "requires_action": status[4],
                    "sequence": status[5],
                    "is_system_status": True,
                },
            )

        self.stdout.write("User statuses seeded.")

        # ---------------------------
        # 2️⃣ Insert User Roles
        # ---------------------------
        user_roles = [
            (1, "USER", "Normal User", True),
        ]

        for role in user_roles:
            UserRoleMaster.objects.get_or_create(
                role_id=role[0],
                defaults={
                    "role_code": role[1],
                    "role_name": role[2],
                    "is_default": role[3],
                },
            )

        self.stdout.write("User roles seeded.")

        # ---------------------------
        # 3️⃣ Create SUPER_ADMIN Role
        # ---------------------------
        super_admin_role, created = AdminRoleMaster.objects.get_or_create(
            role_code="SUPER_ADMIN",
            defaults={
                "role_name": "Super Administrator",
                "description": "System Super Admin",
                "permissions": {"all_access": True},
                "is_system_role": True,
                "is_default": False,
                "level": 10,
            },
        )

        self.stdout.write("SUPER_ADMIN role ensured.")

        # ---------------------------
        # 4️⃣ Create Initial Super Admin User
        # ---------------------------
        username = "superadmin"
        password = "Admin@123"
<<<<<<< HEAD
=======
        email = "superadmin@gmail.com"
>>>>>>> 264fff1 (Update seed initial data)

        existing_admin = AdminUser.objects.filter(username=username).first()

        if not existing_admin:
            hashed_password = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            AdminUser.objects.create(
                username=username,
                email="superadmin@example.com",
                password_hash=hashed_password,
                full_name="Super Admin",
                role_id=super_admin_role.role_id,
                is_super_admin=True,
                is_active=True,
                created_at=timezone.now(),
            )

            self.stdout.write("Super Admin user created.")
        else:
            self.stdout.write("Super Admin already exists.")

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully."))