# This command seeds the admin_users table with a normal admin user.

import bcrypt
from django.core.management.base import BaseCommand
from core.models.admin.admin_users import AdminUser

class Command(BaseCommand):
    help = "Seed the admin_users table with a normal admin user"

    def handle(self, *args, **kwargs):
        # Normal admin credentials
        username = "admin"
        password = "Admin@123"
        email = "admin@example.com"

        # Hash the password
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        # Check if the admin user already exists
        if AdminUser.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"Admin user '{username}' already exists."))
        else:
            # Create the admin user
            AdminUser.objects.create(
                username=username,
                password_hash=hashed_password,
                email=email,
                full_name="Normal Admin",
                role_id=1,  # Assuming role_id 1 corresponds to normal admin
                is_active=True,
                is_super_admin=False
            )
            self.stdout.write(self.style.SUCCESS(f"Admin user '{username}' created successfully."))