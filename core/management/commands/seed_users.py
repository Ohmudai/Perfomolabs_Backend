from django.core.management.base import BaseCommand
import bcrypt

from core.models.user.users import User


class Command(BaseCommand):
    help = "Seed default user for login testing"

    def handle(self, *args, **kwargs):
        email = "developer@gmail.com"
        password = "User@123"

        user = User.objects.filter(email=email).first()

        if not user:
            self.stdout.write(self.style.ERROR("User not found"))
            return

        user.password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        user.failed_login_attempts = 0
        user.locked_until = None
        user.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"User login seeded successfully | email={email} | password={password}"
            )
        )