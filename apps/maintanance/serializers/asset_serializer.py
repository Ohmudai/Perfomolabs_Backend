from rest_framework import serializers
# from apps.maintanance.models import (
#     Asset, AssetCategory, AssetModel, Vendor, Location, Department, User,
#     AssetDocument, AssetMovement, DepreciationRecord,
#     AMCContract, AMCMachineMapping, DepreciationMaster, ActivityLog
# )
from core.models import (Department)
from core.models.user.users import (User)

from apps.maintanance.models import (
    Asset, AssetCategory, AssetModel, Vendor, Location,
    AssetDocument, AssetMovement, DepreciationRecord,
    AMCContract, AMCMachineMapping, DepreciationMaster, ActivityLog,
    AssetRequisition, AssetRequisitionItem,
    PurchaseOrder, PurchaseOrderItem, TechnicianMaster, DefectType
)
from datetime import date


# ================= SUPPORTING SERIALIZERS =================

class AssetCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AssetCategory
        fields = [
            'id', 'name', 'code', 'category_type',
            'requires_maintenance', 'maintenance_frequency_days',
            'description', 'parent', 'is_active'
        ]


class AssetModelSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    oem_vendor_name = serializers.CharField(source='oem_vendor.name', read_only=True)

    class Meta:
        model = AssetModel
        fields = [
            'id', 'category', 'category_name', 'oem_vendor', 'oem_vendor_name', 'manufacturer',
            'model_name', 'model_number', 'asset_name', 'specifications',
            'default_warranty_months', 'weight', 'dimensions',
            'image_url', 'description', 'is_active'
        ]


class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = [
            'id', 'name', 'vendor_type', 'contact_person',
            'email', 'phone', 'address', 'website',
            'payment_terms', 'tax_id', 'rating', 'notes', 'is_active'
        ]


class LocationSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = Location
        fields = [
            'id', 'company', 'company_name', 'name',
            'building_name', 'floor_number', 'room_number',
            'unit', 'line', 'office', 'utility',
            'address', 'is_active'
        ]


# class DepartmentSerializer(serializers.ModelSerializer):
#     company_name = serializers.CharField(source='company.name', read_only=True)

#     class Meta:
#         model = Department
#         fields = [
#             'id', 'company', 'company_name', 'name', 'code',
#             'cost_center_code', 'description', 'is_active'
#         ]


# class UserSerializer(serializers.ModelSerializer):
#     full_name = serializers.SerializerMethodField()

#     class Meta:
#         model = User
#         fields = ['id', 'first_name', 'last_name', 'email', 'phone_number', 'full_name', 'status']

#     def get_full_name(self, obj):
#         return f"{obj.first_name} {obj.last_name}".strip()


class DepreciationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepreciationRecord
        fields = [
            'id', 'asset', 'period_start', 'period_end',
            'depreciation_amount', 'accumulated_depreciation',
            'book_value', 'method', 'rate', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AssetDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssetDocument
        fields = [
            'id', 'asset', 'document_type', 'document_name',
            'file_url', 'file_size', 'mime_type',
            'uploaded_by', 'uploaded_at', 'description'
        ]
        read_only_fields = ['id', 'uploaded_at']


class AssetMovementSerializer(serializers.ModelSerializer):
    from_location_name = serializers.CharField(source='from_location.name', read_only=True, default=None)
    to_location_name = serializers.CharField(source='to_location.name', read_only=True, default=None)
    approved_by_name = serializers.SerializerMethodField()

    class Meta:
        model = AssetMovement
        fields = [
            'id', 'asset', 'transfer_type',
            'from_location', 'from_location_name',
            'to_location', 'to_location_name',
            'transfer_date', 'return_date', 'reason', 'status',
            'condition_before', 'rejection_comment',
            'received_at',
            'approved_by', 'approved_by_name',
            'created_at'
        ]

    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return f"{obj.approved_by.first_name} {obj.approved_by.last_name}".strip()
        return None


# REQUISITION SERIALIZERS

class AssetRequisitionItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='asset_category.name', read_only=True)
    sub_category_name = serializers.CharField(source='asset_sub_category.name', read_only=True)
    model_name = serializers.CharField(source='asset_model.model_name', read_only=True)

    class Meta:
        model = AssetRequisitionItem
        fields = [
            'id', 'asset_category', 'category_name',
            'asset_sub_category', 'sub_category_name',
            'asset_model', 'model_name', 'quantity_requested'
        ]


class AssetRequisitionSerializer(serializers.ModelSerializer):
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    requester_location_name = serializers.CharField(source='requester_location.name', read_only=True, default=None)
    approved_by_name = serializers.SerializerMethodField()
    items = AssetRequisitionItemSerializer(many=True, read_only=True)

    class Meta:
        model = AssetRequisition
        fields = [
            'id', 'requisition_no', 'requested_by', 'requested_by_name',
            'department', 'department_name',
            'requester_location', 'requester_location_name',
            'request_date',
            'status', 'approval_step',
            'approved_by', 'approved_by_name', 'approval_comment',
            'priority', 'purpose', 'justification',
            'expected_delivery_date', 'special_requirements',
            'attachments', 'notes', 'items'
        ]
        read_only_fields = ['id', 'requisition_no', 'request_date']

    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return f"{obj.approved_by.first_name} {obj.approved_by.last_name}".strip()
        return None


# MAIN ASSET SERIALIZERS 

class AssetListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list view"""
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    location_name = serializers.CharField(source='location.name', read_only=True, default=None)
    department_name = serializers.CharField(source='department.name', read_only=True, default=None)
    assigned_user_code = serializers.CharField(source='assigned_user.employee_code', read_only=True, default=None)
    assigned_user_name = serializers.SerializerMethodField()

    class Meta:
        model = Asset
        fields = [
            'id', 'asset_tag', 'name', 'serial_number',
            'category', 'category_name',
            'status', 'condition', 'current_value',
            'location', 'location_name',
            'floor', 'line',
            'department', 'department_name',
            'assigned_user', 'assigned_user_code', 'assigned_user_name',
            'qr_code'
        ]

    def get_assigned_user_name(self, obj):
        if obj.assigned_user:
            return obj.assigned_user.get_full_name()
        return None


class AssetSerializer(serializers.ModelSerializer):
    """Full serializer for detail/create/update"""
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    # model_name and model_name_display both expose the human-readable model name
    model_name_display = serializers.CharField(source='model.model_name', read_only=True, default=None)
    model_name = serializers.CharField(source='model.model_name', read_only=True, default=None)
    # vendor_name falls back to model.oem_vendor if Asset.vendor FK is NULL
    vendor_name = serializers.SerializerMethodField()
    location_name = serializers.CharField(source='location.name', read_only=True, default=None)
    department_name = serializers.CharField(source='department.name', read_only=True, default=None)
    assigned_user_code = serializers.CharField(source='assigned_user.employee_code', read_only=True, default=None)
    assigned_user_name = serializers.SerializerMethodField()
    assigned_user_full_name = serializers.SerializerMethodField()

    # Nested read data
    documents = AssetDocumentSerializer(source='assetdocument_set', many=True, read_only=True)
    movements = AssetMovementSerializer(source='assetmovement_set', many=True, read_only=True)
    depreciation_history = DepreciationRecordSerializer(source='depreciation_records', many=True, read_only=True)

    class Meta:
        model = Asset
        fields = [
            'id', 'asset_tag', 'qr_code', 'name', 'serial_number',
            'category', 'category_name',
            'model', 'model_name', 'model_name_display',
            'vendor', 'vendor_name',
            'purchase_date', 'purchase_price', 'invoice_number',
            'purchase_order_number',
            'warranty_start', 'warranty_end', 'is_under_warranty',
            'amc_contract',
            'depreciation_method', 'depreciation_rate',
            'useful_life', 'salvage_value',
            'current_value', 'accumulated_depreciation',
            'status', 'condition',
            'location', 'location_name',
            'floor', 'line',
            'department', 'department_name',
            'assigned_user', 'assigned_user_code', 'assigned_user_name', 'assigned_user_full_name',
            'last_maintenance_date', 'next_maintenance_date', 'last_scan',
            'notes',
            'installation_status', 'installed_by',
            'gr_date',
            'documents', 'movements', 'depreciation_history',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'asset_tag', 'qr_code', 'current_value',
            'accumulated_depreciation', 'is_under_warranty',
            'created_at', 'updated_at'
        ]

    def get_vendor_name(self, obj):
        """Return vendor name from Asset.vendor FK, falling back to model.oem_vendor if blank."""
        if obj.vendor_id and obj.vendor:
            return obj.vendor.name
        if obj.model_id and obj.model and obj.model.oem_vendor_id and obj.model.oem_vendor:
            return obj.model.oem_vendor.name
        return None

    def get_assigned_user_name(self, obj):
        if obj.assigned_user:
            return obj.assigned_user.get_full_name()
        return None

    def get_assigned_user_full_name(self, obj):
        if obj.assigned_user:
            return f"{obj.assigned_user.first_name} {obj.assigned_user.last_name}".strip()
        return None

    def validate_serial_number(self, value):
        if value:
            instance = self.instance
            model_id = self.initial_data.get('model')
            query = Asset.objects.filter(serial_number=value, model_id=model_id, deleted_at__isnull=True)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                raise serializers.ValidationError('An asset with this serial number already exists for this model.')
        return value

    def validate_purchase_price(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Purchase price must be 0 or greater.')
        return value

    def validate_depreciation_rate(self, value):
        if value is not None and (value < 0 or value > 100):
            raise serializers.ValidationError('Depreciation rate must be between 0 and 100.')
        return value

    def validate_useful_life(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError('Useful life must be greater than 0.')
        return value

    def validate(self, data):
        errors = {}

        # Mandatory fields validation
        required_fields = {
            'location': 'Location',
            'assigned_user': 'Assignment',
            # amc_contract is OPTIONAL — not all assets are under AMC
        }
        
        for field, label in required_fields.items():
            if not data.get(field):
                errors[field] = f'{label} is required.'

        warranty_start = data.get('warranty_start')
        warranty_end = data.get('warranty_end')
        
        if not warranty_start or not warranty_end:
            errors['warranty'] = 'Both Warranty Start and End dates are required.'
        elif warranty_end < warranty_start:
            errors['warranty_end'] = 'Warranty end date must be after start date.'

        if errors:
            raise serializers.ValidationError(errors)

        if warranty_end:
            data['is_under_warranty'] = warranty_end >= date.today()
        else:
            data['is_under_warranty'] = False

        # Enforce model-based category & vendor
        model = data.get('model')

        if model:
            data['category'] = model.category
            data['vendor'] = model.oem_vendor

        return data

    def to_internal_value(self, data):
        """
        Convert empty strings to None for FK fields
        """
        fields_to_fix = [
            'category', 'model', 'vendor',
            'location', 'department', 'assigned_user'
        ]

        for field in fields_to_fix:
            if data.get(field) == "":
                data[field] = None

        return super().to_internal_value(data)

    def create(self, validated_data):
        """Auto-populate category and vendor from selected model"""
        model = validated_data.get('model')

        if model:
            validated_data['category'] = model.category
            validated_data['vendor'] = model.oem_vendor

        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Auto-populate category and vendor from selected model"""
        model = validated_data.get('model')

        if model:
            validated_data['category'] = model.category
            validated_data['vendor'] = model.oem_vendor

        return super().update(instance, validated_data)


# AMC CONTRACT SERIALIZER

class AMCContractSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.name', read_only=True, default=None)

    class Meta:
        model = AMCContract
        fields = [
            'id', 'contract_number', 'vendor', 'vendor_name',
            'start_date', 'end_date', 'status', 'remarks', 'is_active'
        ]


class AMCMachineMappingSerializer(serializers.ModelSerializer):
    contract_number = serializers.CharField(source='amc_contract.contract_number', read_only=True)
    asset_tag = serializers.CharField(source='asset.asset_tag', read_only=True, default=None)
    asset_name = serializers.CharField(source='asset.name', read_only=True, default=None)

    class Meta:
        model = AMCMachineMapping
        fields = [
            'id', 'amc_contract', 'contract_number',
            'asset', 'asset_tag', 'asset_name',
            'serial_number', 'is_active'
        ]


# DEPRECIATION MASTER SERIALIZER 

class DepreciationMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepreciationMaster
        fields = ['id', 'method', 'rate', 'description', 'is_active']


# ACTIVITY LOG SERIALIZER

class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = [
            'id', 'user', 'action', 'module', 'record_id',
            'data_before', 'data_after', 'description', 'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']


#PURCHASE ORDER SERIALIZERS 

class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseOrderItem
        fields = [
            'id', 'sno',
            'hsn_code', 'item_description', 'specification',
            'quantity', 'unit', 'rate', 'taxable_value',
            'cgst_percent', 'cgst_amount',
            'sgst_percent', 'sgst_amount',
            'igst_percent', 'igst_amount',
            'total_amount',
        ]


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    vendor_display_name = serializers.CharField(
        source='vendor.name', read_only=True, default=None
    )

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'status', 'document_type',

            # Company Header
            'company_name', 'company_pan', 'company_cin', 'company_gstin',

            # Vendor Details
            'vendor', 'vendor_display_name',
            'vendor_name', 'vendor_address', 'vendor_state',
            'vendor_pin_code', 'vendor_gstin', 'vendor_code',

            # PO Info
            'po_date', 'quotation_number', 'quotation_date',

            # Shipping Details
            'ship_to', 'mode_of_dispatch', 'valid_upto',
            'payment_terms', 'po_creation_date',

            # Summary (auto-calculated)
            'total_quantity', 'total_taxable_value',
            'total_cgst_amount', 'total_sgst_amount', 'total_igst_amount',
            'grand_total', 'amount_in_words',

            # Terms & Conditions
            'terms_payment', 'terms_delivery', 'terms_taxes',
            'terms_freight', 'notes',

            # Approval
            'prepared_by', 'approved_by_name', 'accepted_by',

            # Asset PO Fields
            'account_assignment', 'asset_number',
            'purchasing_organization', 'purchasing_group',
            'company_code', 'plant_id',

            # Nested items
            'items',

            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'po_number', 'created_at', 'updated_at']


class PurchaseOrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for the PO list view."""
    grn_id = serializers.SerializerMethodField()
    vendor_display_name = serializers.CharField(
        source='vendor.name', read_only=True, default=None
    )

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'po_date', 'status', 'document_type',
            'workflow_status', 'workflow_approved_at',
            'vendor_name', 'vendor_display_name',
            'grand_total', 'amount_in_words',
            'prepared_by', 'created_at', 'grn_id'
        ]

    def get_grn_id(self, obj):
        # Return the ID of the first non-deleted GRN linked to this PO
        grn = obj.grns.filter(deleted_at__isnull=True).first()
        return grn.id if grn else None

class TechnicianMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = TechnicianMaster
        fields = [
            'id', 'technician_id', 'first_name', 'last_name',
            'email', 'phone_number', 'is_active', 'created_at', 'updated_at'
        ]

# CHECKLIST MASTER SERIALIZERS

from apps.maintanance.models import ActivityTemplate, ChecklistMaster, AssetChecklistMapping

class ActivityTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityTemplate
        fields = ['id', 'name', 'description', 'is_active', 'created_at', 'updated_at']

class ChecklistMasterSerializer(serializers.ModelSerializer):
    activity_template_name = serializers.CharField(source='activity_template.name', read_only=True, default=None)
    asset_category_name = serializers.CharField(source='asset_category.name', read_only=True, default=None)

    class Meta:
        model = ChecklistMaster
        fields = [
            'id', 'checklist_id', 'name', 
            'activity_template', 'activity_template_name',
            'asset_category', 'asset_category_name',
            'frequency', 'custom_frequency_days', 'schedule_type',
            'description', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'checklist_id', 'created_at', 'updated_at']

class AssetChecklistMappingSerializer(serializers.ModelSerializer):
    asset_tag = serializers.CharField(source='asset.asset_tag', read_only=True, default=None)
    checklist_name = serializers.CharField(source='checklist.name', read_only=True, default=None)

    class Meta:
        model = AssetChecklistMapping
        fields = [
            'id', 'asset', 'asset_tag', 
            'checklist', 'checklist_name', 
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class DefectTypeMasterSerializer(serializers.ModelSerializer):
    asset_category_name = serializers.CharField(source='asset_category.name', read_only=True, default=None)
    created_by_name = serializers.CharField(source='created_by.first_name', read_only=True, default=None)

    class Meta:
        model = DefectType
        fields = [
            'id', 'name', 'defect_code', 'asset_category', 'asset_category_name',
            'description', 'is_active', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']