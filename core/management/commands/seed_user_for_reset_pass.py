from django.core.management.base import BaseCommand
import bcrypt
from django.utils import timezone

from core.models.user.users import User
from core.models.user.user_role_master import UserRoleMaster
from core.models.user.user_status_master import UserStatusMaster


class Command(BaseCommand):
    help = "Seed default user for login testing"

    def handle(self, *args, **kwargs):
        email = "performolabsindiapvt@gmail.com"
        password = "performo@admin"

        role = UserRoleMaster.objects.filter(role_code="USER").first()
        if not role:
            self.stdout.write(self.style.ERROR("USER role not found"))
            return

        status = UserStatusMaster.objects.filter(status_code="ACTIVE").first()
        if not status:
            self.stdout.write(self.style.ERROR("ACTIVE user status not found"))
            return

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        user = User.objects.filter(email=email).first()

        if not user:
            User.objects.create(
                email=email,
                password_hash=hashed_password,
                role_id=role.role_id,
                status_id=status.status_id,   
                is_active=True,
                failed_login_attempts=0,
                locked_until=None,
                created_at=timezone.now()
            )
            self.stdout.write(self.style.SUCCESS(f"User created | {email}"))
        else:
            user.password_hash = hashed_password
            user.failed_login_attempts = 0
            user.locked_until = None
            user.save()
            self.stdout.write(self.style.SUCCESS(f"User updated | {email}"))

        self.stdout.write(
            self.style.SUCCESS(
                f"Login credentials → email={email} | password={password}"
            )
        )