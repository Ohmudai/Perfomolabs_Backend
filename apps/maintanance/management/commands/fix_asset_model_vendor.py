"""
Management command: fix_asset_model_vendor

Fixes two data integrity issues caused by the get_or_create_model bug:

1.  AssetModel records whose model_name is a pure integer string (e.g. "4")
    were auto-created when the frontend sent a numeric model PK as the name.
    For each such "broken" model record, if a real AssetModel with that PK exists,
    all assets pointing to the broken record are re-linked to the real one.

2.  Asset records whose vendor FK is NULL are backfilled from model.oem_vendor
    (matching the logic in Asset.save()).

Run with:
    python manage.py fix_asset_model_vendor
    python manage.py fix_asset_model_vendor --dry-run   # preview only
"""

from django.core.management.base import BaseCommand
from apps.maintanance.models import Asset, AssetModel


class Command(BaseCommand):
    help = "Fix assets with broken model names (numeric IDs) and missing vendor FKs"

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Preview changes without applying them',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN - no changes will be saved\n"))

        # Step 1: Find AssetModel records whose name is a pure integer
        self.stdout.write("Step 1: Looking for AssetModel records with numeric model_name...")
        broken_models = [m for m in AssetModel.objects.all() if m.model_name.strip().isdigit()]

        if not broken_models:
            self.stdout.write(self.style.SUCCESS("  No broken model records found."))
        else:
            for broken in broken_models:
                numeric_pk = int(broken.model_name.strip())
                self.stdout.write(
                    "  Found broken AssetModel id=%d, model_name='%s' (looks like PK %d)" % (
                        broken.id, broken.model_name, numeric_pk
                    )
                )

                # Try to find the real model by that PK
                try:
                    real_model = AssetModel.objects.get(pk=numeric_pk)
                except AssetModel.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(
                            "    Real AssetModel with pk=%d not found - skipping." % numeric_pk
                        )
                    )
                    continue

                if real_model.id == broken.id:
                    self.stdout.write(
                        self.style.WARNING(
                            "    Broken record IS the real model (same PK) - skipping relinking."
                        )
                    )
                    continue

                # Re-link all assets pointing to the broken record => the real one
                affected_assets = Asset.objects.filter(model=broken)
                self.stdout.write(
                    "    Real model: id=%d, model_name='%s'" % (real_model.id, real_model.model_name)
                )
                self.stdout.write("    Assets to re-link: %d" % affected_assets.count())

                for asset in affected_assets:
                    self.stdout.write(
                        "      Asset id=%d tag=%s: model %d('%s') => %d('%s')" % (
                            asset.id, asset.asset_tag,
                            broken.id, broken.model_name,
                            real_model.id, real_model.model_name
                        )
                    )
                    if not dry_run:
                        asset.model = real_model
                        asset.category = real_model.category
                        asset.vendor = real_model.oem_vendor
                        asset.save(update_fields=['model', 'category', 'vendor'])

        # Step 2: Backfill vendor FK from model.oem_vendor where vendor is NULL
        self.stdout.write("\nStep 2: Backfilling NULL vendor FKs from model.oem_vendor...")
        assets_missing_vendor = Asset.objects.filter(
            vendor__isnull=True,
            model__isnull=False,
            deleted_at__isnull=True,
        ).select_related('model', 'model__oem_vendor')

        fixed_count = 0
        for asset in assets_missing_vendor:
            oem = asset.model.oem_vendor if asset.model else None
            if oem:
                self.stdout.write(
                    "  Asset id=%d tag=%s: vendor NULL => '%s' (id=%d)" % (
                        asset.id, asset.asset_tag, oem.name, oem.id
                    )
                )
                if not dry_run:
                    asset.vendor = oem
                    asset.save(update_fields=['vendor'])
                fixed_count += 1
            else:
                self.stdout.write(
                    "  Asset id=%d tag=%s: vendor NULL and model has no oem_vendor - skipping" % (
                        asset.id, asset.asset_tag
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                "\nDone. Vendor backfill: %d asset(s) %s updated." % (
                    fixed_count, 'would be' if dry_run else ''
                )
            )
        )
