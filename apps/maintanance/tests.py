from django.test import TestCase
from django.utils import timezone
from core.models import Tenant
from apps.maintanance.models import (
    Asset, AssetCategory, ChecklistMaster, AssetChecklistMapping,
    MaintenanceRequest, MaintenanceRequestChecklist
)

class MaintenanceRequestChecklistTestCase(TestCase):
    def setUp(self):
        from core.models import Company
        self.company = Company.objects.create(
            name="Test Company",
            company_type="Private",
            code="TST",
            address="Test Address",
            phone="1234567890",
            email="test@example.com"
        )
        self.tenant = self.company.tenant
        
        # Create an Asset Category
        self.category = AssetCategory.objects.create(
            tenant=self.tenant,
            name="Pumps",
            code="PMP",
            category_type="Mechanical",
            requires_maintenance=True,
            maintenance_frequency_days=30
        )
        
        # Create an Asset
        self.asset = Asset.objects.create(
            tenant=self.tenant,
            asset_tag="PMP-001",
            name="Main Water Pump",
            category=self.category,
            depreciation_method="Straight Line",
            depreciation_rate=10.0,
            useful_life=10,
            salvage_value=0.0,
            status="Active",
            condition="Good"
        )
        
        # Create a Checklist Master linked to the category
        self.category_checklist = ChecklistMaster.objects.create(
            tenant=self.tenant,
            checklist_id="CL-CAT-01",
            name="Check pump pressure",
            asset_category=self.category,
            status="Active"
        )
        
        # Create another Checklist Master (unlinked to any category)
        self.unlinked_checklist = ChecklistMaster.objects.create(
            tenant=self.tenant,
            checklist_id="CL-UNL-01",
            name="Calibrate flow rate",
            status="Active"
        )

    def test_category_wise_checklist_auto_assignment(self):
        """
        Verify that a new MaintenanceRequest automatically inherits the checklist
        mapped to the asset's category if no asset-specific mapping exists.
        """
        req = MaintenanceRequest.objects.create(
            tenant=self.tenant,
            asset=self.asset,
            description="Monthly pump checkup",
            priority="Medium",
            status="Open"
        )
        
        # Check that the category checklist was linked
        checklists = req.checklists.all()
        self.assertEqual(checklists.count(), 1)
        self.assertEqual(checklists[0].checklist_master, self.category_checklist)

    def test_asset_wise_checklist_override(self):
        """
        Verify that if an asset-specific mapping exists, it overrides the category mapping.
        """
        # Create a direct mapping for the asset to the unlinked checklist
        AssetChecklistMapping.objects.create(
            tenant=self.tenant,
            asset=self.asset,
            checklist=self.unlinked_checklist,
            is_active=True
        )
        
        req = MaintenanceRequest.objects.create(
            tenant=self.tenant,
            asset=self.asset,
            description="Monthly pump checkup with override",
            priority="Medium",
            status="Open"
        )
        
        # Check that only the asset-specific checklist was linked (not the category-wise one)
        checklists = req.checklists.all()
        self.assertEqual(checklists.count(), 1)
        self.assertEqual(checklists[0].checklist_master, self.unlinked_checklist)

