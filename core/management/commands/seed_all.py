from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Run all seed commands"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("Starting all seed commands..."))

        try:
            call_command("seed_initial_data")
            call_command("seed_users")
            call_command("seed_admin_users")
            call_command("seed_user_for_reset_pass")
            call_command("seed_tenants")
            call_command("seed_roles")
            call_command("seed_companies")
            call_command("seed_departments")


            self.stdout.write(self.style.SUCCESS("All seeds executed successfully!"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Seeding failed: {str(e)}"))
            raise e