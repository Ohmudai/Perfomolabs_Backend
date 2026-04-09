from django.core.management.base import BaseCommand
from core.models.user.user_status_master import UserStatusMaster


class Command(BaseCommand):
    help = "Seed User Status Master data"

    def handle(self, *args, **kwargs):
        statuses = [
            {
                "status_code": "ACTIVE",
                "status_name": "Active",
                "description": "User can login and access system",
                "allow_login": True,
                "requires_action": False,
                "sequence": 1,
            },
            {
                "status_code": "INACTIVE",
                "status_name": "Inactive",
                "description": "User cannot login",
                "allow_login": False,
                "requires_action": False,
                "sequence": 2,
            },
            {
                "status_code": "LOCKED",
                "status_name": "Locked",
                "description": "User account locked due to failed attempts",
                "allow_login": False,
                "requires_action": True,
                "sequence": 3,
            },
            {
                "status_code": "PENDING",
                "status_name": "Pending",
                "description": "User needs to complete onboarding",
                "allow_login": False,
                "requires_action": True,
                "sequence": 4,
            },
        ]

        for status in statuses:
            obj, created = UserStatusMaster.objects.update_or_create(
                status_code=status["status_code"],
                defaults=status
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"Created: {status['status_code']}"))
            else:
                self.stdout.write(self.style.WARNING(f"Updated: {status['status_code']}"))

        self.stdout.write(self.style.SUCCESS("User Status seeding completed"))