"""
Django Management Command: run_maintenance_scheduler
=====================================================
Usage:
    python manage.py run_maintenance_scheduler
    python manage.py run_maintenance_scheduler --tenant-id 1
    python manage.py run_maintenance_scheduler --dry-run

This command can be wired to:
  - OS cron / Windows Task Scheduler
  - Celery beat (call management.call_command in a periodic task)
  - Any CI/CD pipeline
"""

import logging

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.maintanance.services.schedule_service import run_due_schedules

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = (
        'Run the maintenance scheduler: find all Active schedules with '
        'next_due_date <= now and auto-generate Maintenance Requests.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--tenant-id',
            type=int,
            default=None,
            help='Restrict execution to a specific tenant ID.',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            default=False,
            help='Preview due schedules without creating any requests.',
        )

    def handle(self, *args, **options):
        tenant_id = options.get('tenant_id')
        dry_run = options.get('dry_run')

        self.stdout.write(
            self.style.NOTICE(
                f"[{timezone.now().isoformat()}] Starting maintenance scheduler "
                f"(tenant_id={tenant_id}, dry_run={dry_run}) …"
            )
        )

        # Resolve tenant object if provided
        tenant = None
        if tenant_id:
            try:
                from core.models import Tenant
                tenant = Tenant.objects.get(pk=tenant_id)
            except Exception as exc:
                raise CommandError(f"Tenant {tenant_id} not found: {exc}")

        if dry_run:
            from apps.maintanance.models import MaintenanceSchedule

            qs = MaintenanceSchedule.objects.filter(
                status='Active',
                next_due_date__lte=timezone.now(),
                deleted_at__isnull=True,
            )
            if tenant:
                qs = qs.filter(tenant=tenant)

            count = qs.count()
            self.stdout.write(
                self.style.WARNING(
                    f"[DRY RUN] {count} schedule(s) would be executed."
                )
            )
            for s in qs:
                self.stdout.write(
                    f"  → Schedule {s.id} | Asset: {s.asset.asset_tag} "
                    f"| Freq: {s.frequency} | Due: {s.next_due_date}"
                )
            return

        try:
            results = run_due_schedules(tenant=tenant)
        except Exception as exc:
            logger.exception("Scheduler failed: %s", exc)
            raise CommandError(f"Scheduler run failed: {exc}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Scheduler complete — "
                f"total={results['total']}, "
                f"success={results['success']}, "
                f"skipped={results['skipped']}, "
                f"failed={results['failed']}"
            )
        )
