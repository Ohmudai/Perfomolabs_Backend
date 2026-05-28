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


from rest_framework.test import APITestCase
from apps.maintanance.models import ChecklistExecution, ChecklistExecutionItem, ChecklistFaultHistory, TechnicianMaster

class ChecklistExecutionTestCase(APITestCase):
    def setUp(self):
        from core.models import Company, Tenant
        self.company = Company.objects.create(
            name="Execution Test Company",
            company_type="Private",
            code="ETC",
            address="Test Address",
            phone="1234567890",
            email="test@example.com"
        )
        self.tenant = self.company.tenant
        
        self.category = AssetCategory.objects.create(
            tenant=self.tenant,
            name="HVAC Units",
            code="HVC",
            category_type="Electrical",
            requires_maintenance=True,
            maintenance_frequency_days=30
        )
        
        self.asset = Asset.objects.create(
            tenant=self.tenant,
            asset_tag="HVC-001",
            name="Main Chiller Unit",
            category=self.category,
            depreciation_method="Straight Line",
            depreciation_rate=10.0,
            useful_life=10,
            salvage_value=0.0,
            status="Active",
            condition="Good"
        )
        
        self.technician = TechnicianMaster.objects.create(
            tenant=self.tenant,
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            phone_number="1234567890",
            is_active=True
        )

        self.checklist = ChecklistMaster.objects.create(
            tenant=self.tenant,
            checklist_id="CL-TEST-01",
            name="Verify coolant level",
            status="Active"
        )

        # Map direct asset checklist
        AssetChecklistMapping.objects.create(
            tenant=self.tenant,
            asset=self.asset,
            checklist=self.checklist,
            is_active=True
        )

    def test_checklist_execution_creation_and_api(self):
        # 1. Verify GET /api/checklist/asset/{id}/ endpoint
        response = self.client.get(f'/api/checklist/asset/{self.asset.id}/')
        self.assertEqual(response.status_code, 200)
        res_data = response.json()
        self.assertTrue(res_data['status'])
        self.assertEqual(res_data['result']['asset']['name'], "Main Chiller Unit")
        self.assertEqual(len(res_data['result']['assigned_checklist_items']), 1)
        self.assertEqual(res_data['result']['assigned_checklist_items'][0]['label'], "Verify coolant level")

        # 2. Verify POST /api/checklist/create/
        payload = {
            "asset_id": self.asset.id,
            "technician_id": self.technician.id,
            "checklist_master_id": self.checklist.id,
            "maintenance_date": "2026-05-25",
            "next_maintenance_date": "2026-06-25",
            "priority": "High",
            "status": "Completed",
            "observations": "Coolant was low, topped up.",
            "remarks": "No structural issues.",
            "faults_identified": "Minor coolant hose leak.",
            "recommended_actions": "Replace hose next week.",
            "items": [
                {
                    "checklist_item": "Verify coolant level",
                    "is_completed": True,
                    "item_remarks": "Topped up 1L coolant"
                }
            ]
        }
        
        response = self.client.post('/api/checklist/create/', data=payload, format='json')
        self.assertEqual(response.status_code, 201)
        res_data = response.json()
        self.assertTrue(res_data['status'])
        execution_id = res_data['result']['id']
        
        # Verify db models saved
        execution = ChecklistExecution.objects.get(pk=execution_id)
        self.assertEqual(execution.status, 'Completed')
        self.assertEqual(execution.items.count(), 1)
        self.assertEqual(execution.items.first().checklist_item, "Verify coolant level")
        self.assertTrue(execution.items.first().is_completed)
        self.assertEqual(execution.fault_history.count(), 1)
        self.assertEqual(execution.fault_history.first().fault_title, "Fault on 2026-05-25")
        
        # Verify asset was updated
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.last_maintenance_date.isoformat(), "2026-05-25")
        self.assertEqual(self.asset.next_maintenance_date.isoformat(), "2026-06-25")

        # 3. Verify GET /api/checklist/list/
        response = self.client.get('/api/checklist/list/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['totalRecords'], 1)

        # 4. Verify GET /api/checklist/details/{id}/
        response = self.client.get(f'/api/checklist/details/{execution_id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['result']['priority'], 'High')

        # 5. Verify PATCH /api/checklist/status/{id}/
        response = self.client.patch(f'/api/checklist/status/{execution_id}/', data={"status": "Closed"}, format='json')
        self.assertEqual(response.status_code, 200)
        execution.refresh_from_db()
        self.assertEqual(execution.status, 'Closed')


