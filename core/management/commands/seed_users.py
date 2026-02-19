import bcrypt
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models.user.user_status_master import UserStatusMaster
from core.models.user.users import User


class Command(BaseCommand):
    help = "Seed one normal user and one admin user in users table"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding users...")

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
        self.stdout.write("User statuses ensured.")


        #  Normal User
        users_to_create = [
            {
                "username": "developer",
                "email": "developer@gmail.com",
                "password": "performo@2026",
                "full_name": "Developer",
                "role_id": 2,  
                "status_id": 2,
                "permissions": {}, 
            },
            {
                "username": "adminuser",
                "email": "adminuser@gmail.com",
                "password": "Admin@123",
                "full_name": "Admin User",
                "role_id": 1,  # Admin role
                "status_id": 2,
                "permissions": {"admin_access": True},  # Gives admin privileges
            },
        ]

        for u in users_to_create:
            existing_user = User.objects.filter(username=u["username"]).first()
            if existing_user:
                self.stdout.write(f"{u['username']} already exists.")
                continue

            hashed_password = bcrypt.hashpw(u["password"].encode("utf-8"), bcrypt.gensalt()).decode(
                "utf-8"
            )

            User.objects.create(
                username=u["username"],
                email=u["email"],
                password_hash=hashed_password,
                full_name=u["full_name"],
                role_id=u["role_id"],
                status_id=u["status_id"],
                permissions=u.get("permissions", {}),
                is_active=True,
                created_at=timezone.now(),
            )
            self.stdout.write(f"{u['username']} created successfully.")

        self.stdout.write(self.style.SUCCESS("Seeding normal and admin user completed."))
