from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Run all seed commands"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("Starting all seed commands..."))

        try:
            call_command("seed_user_roles")
            call_command("seed_3_admins")
            # call_command("seed_tenants")           # Tenant must exist first
            # call_command("seed_roles")             # Role depends on Tenant
            # call_command("seed_companies")         # Company depends on Tenant
            # call_command("seed_departments")       # Department depends on Tenant & Company
            # call_command("seed_user_status")  
            # call_command("seed_all_users")
            # call_command("seed_users")             # Users depend on Role, Tenant, Department
            # call_command("seed_admin_users")       # Admin users (if separate)
            # call_command("seed_user_for_reset_pass")  # Any additional user setup
            # call_command("seed_initial_data")      # User statuses, old roles if needed
            self.stdout.write(self.style.SUCCESS("All seeds executed successfully!"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Seeding failed: {str(e)}"))
            raise e