from django.core.management.base import BaseCommand
import bcrypt
from django.utils import timezone

from core.models.user.users import User


class Command(BaseCommand):
    help = "Seed default user for login testing"

    def handle(self, *args, **kwargs):
        email = "developer@gmail.com"
        password = "User@123"

        user = User.objects.filter(email=email).first()

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        if not user:
            
            user = User.objects.create(
                email=email,
                password_hash=hashed_password,
                is_active=True,
                failed_login_attempts=0,
                locked_until=None,
                created_at=timezone.now()
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f"User created successfully | email={email}"
                )
            )
        else:
            user.password_hash = hashed_password
            user.failed_login_attempts = 0
            user.locked_until = None
            user.save()

            self.stdout.write(
                self.style.SUCCESS(
                    f"User password reset successfully | email={email}"
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Login credentials → email={email} | password={password}"
            )
        )