from rest_framework import serializers
from apps.maintanance.models import (
    TechnicianMaster, MaintenanceRequest, MaintenanceLog,
    MaintenanceAttachment, SparePart, MaintenancePartsUsage,
    MaintenanceResolution, DefectType, Asset,
    MaintenanceRequestChecklist, ChecklistMaster
)


_PRIORITY_MAP = {
    'LOW': 'Low',
    'MEDIUM': 'Medium',
    'HIGH': 'High',
    'URGENT': 'High', 
}

_STATUS_MAP = {
    'OPEN': 'Open',
    'ASSIGNED': 'Assigned',
    'IN_PROGRESS': 'In Progress',
    'COMPLETED': 'Completed',
    'CLOSED': 'Closed',
}


def normalize_priority(value):
    """Normalize frontend UPPERCASE priority to model Title-case."""
    if not value:
        return 'Medium'
    upper = value.upper().strip()
    if upper in _PRIORITY_MAP:
        return _PRIORITY_MAP[upper]
    return value.title()


def normalize_status(value):
    """Normalize frontend UPPERCASE/snake_case status to model Title-case."""
    if not value:
        return 'Open'
    upper = value.upper().strip()
    if upper in _STATUS_MAP:
        return _STATUS_MAP[upper]
    return value


# Supporting Serializers

class TechnicianSerializer(serializers.ModelSerializer):
    # The frontend wo-assign component builds the label as `${t.name} (${t.department})`.
    # Technician model has no department FK — expose `type` as `department` for compatibility.
    department = serializers.SerializerMethodField()

    class Meta:
        model = TechnicianMaster
        fields = [
            'id', 'name', 'email', 'phone',
            'type', 'department', 'availability_status', 'is_active'
        ]

    def get_department(self, obj):
        """Return technician type as department label for frontend compatibility."""
        return obj.type or 'General'


class MaintenanceAttachmentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = MaintenanceAttachment
        fields = ['id', 'request', 'file', 'file_url', 'file_type', 'uploaded_by', 'created_at']
        read_only_fields = ['file_url', 'created_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return str(obj.file) if obj.file else None


class MaintenanceLogSerializer(serializers.ModelSerializer):
    technician_name = serializers.CharField(source='technician.name', read_only=True)

    class Meta:
        model = MaintenanceLog
        fields = [
            'id', 'request', 'technician', 'technician_name',
            'work_notes', 'time_spent', 'status_update',
            'created_at'
        ]
        read_only_fields = ['created_at']


class MaintenancePartsUsageSerializer(serializers.ModelSerializer):
    part_name = serializers.CharField(source='part.name', read_only=True)
    unit_cost = serializers.DecimalField(source='part.unit_cost', max_digits=15, decimal_places=2, read_only=True)

    class Meta:
        model = MaintenancePartsUsage
        fields = ['id', 'request', 'part', 'part_name', 'quantity_used', 'total_cost', 'unit_cost']
        read_only_fields = ['total_cost', 'unit_cost']


class MaintenanceResolutionSerializer(serializers.ModelSerializer):
    resolved_by_name = serializers.CharField(source='resolved_by.name', read_only=True)

    class Meta:
        model = MaintenanceResolution
        fields = [
            'id', 'request', 'root_cause', 'resolution_summary',
            'resolved_by', 'resolved_by_name', 'resolved_at', 'closure_confirmed'
        ]


# Checklist Serializer 

class MaintenanceRequestChecklistSerializer(serializers.ModelSerializer):
    checklist_name = serializers.CharField(source='checklist_master.name', read_only=True)
    checklist_id = serializers.CharField(source='checklist_master.checklist_id', read_only=True)
    activity_template_name = serializers.CharField(source='checklist_master.activity_template.name', read_only=True, default=None)

    class Meta:
        model = MaintenanceRequestChecklist
        fields = [
            'id', 'checklist_master', 'checklist_name', 'checklist_id',
            'activity_template_name', 'is_completed', 'completed_at', 'completed_by', 'notes'
        ]
        read_only_fields = ['id', 'checklist_name', 'checklist_id', 'activity_template_name', 'completed_at', 'completed_by']


# Main Request Serializer 

class MaintenanceRequestSerializer(serializers.ModelSerializer):
    # Read-only resolved fields from related models 
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    asset_tag = serializers.CharField(source='asset.asset_tag', read_only=True)
    serial_number = serializers.CharField(source='asset.serial_number', read_only=True)
    location = serializers.CharField(source='asset.location.name', read_only=True)
    line = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    technician_name = serializers.SerializerMethodField()
    technician_id = serializers.SerializerMethodField()

    # Write-only: accept asset_id from frontend, map → FK 'asset' 
    asset_id = serializers.PrimaryKeyRelatedField(
        queryset=Asset.objects.filter(deleted_at__isnull=True),
        source='asset',
        write_only=True
    )

    # ── defect_type: read as string, write as string (auto creates DefectType) ─
    defect_type = serializers.SerializerMethodField()
    defect_type_input = serializers.CharField(
        write_only=True, required=False, allow_blank=True, allow_null=True
    )

    # priority / status: accept uppercase, normalize internally 
    priority = serializers.CharField(required=False, allow_blank=True)
    status = serializers.CharField(required=False, allow_blank=True)

    # Nested read data 
    work_logs = MaintenanceLogSerializer(source='logs', many=True, read_only=True)
    attachments = MaintenanceAttachmentSerializer(many=True, read_only=True)
    spare_parts = MaintenancePartsUsageSerializer(source='parts_usage', many=True, read_only=True)
    resolution = MaintenanceResolutionSerializer(read_only=True)
    checklists = MaintenanceRequestChecklistSerializer(many=True, read_only=True)

    # Convenience aliases for frontend 
    wo_number = serializers.CharField(source='request_number', read_only=True)
    created_date = serializers.DateTimeField(source='created_at', read_only=True)
    updated_date = serializers.DateTimeField(source='updated_at', read_only=True)

    class Meta:
        model = MaintenanceRequest
        fields = [
            'id', 'wo_number', 'request_number',
            # Asset FK (write-only via asset_id, read-only via asset_*)
            'asset', 'asset_id', 'asset_name', 'asset_tag', 'serial_number',
            'location', 'line', 'department',
            # Defect type
            'defect_type', 'defect_type_input',
            # Core fields
            'description', 'priority', 'status',
            # Technician (write via assigned_to FK, read via technician_*)
            'assigned_to', 'technician_id', 'technician_name',
            # Meta
            'created_by', 'created_date', 'updated_date', 'sla_due_date',
            # Nested
            'work_logs', 'attachments', 'spare_parts', 'resolution', 'checklists',
        ]
        read_only_fields = ['asset', 'request_number', 'created_at', 'updated_at']

    def get_defect_type(self, obj):
        if obj.defect_type:
            return obj.defect_type.name
        return None

    def get_line(self, obj):
        try:
            return obj.asset.location.line if obj.asset and obj.asset.location else None
        except Exception:
            return None

    def get_department(self, obj):
        try:
            return obj.asset.department.name if obj.asset and obj.asset.department else None
        except Exception:
            return None

    def get_technician_name(self, obj):
        try:
            return obj.assigned_to.name if obj.assigned_to else None
        except Exception:
            return None

    def get_technician_id(self, obj):
        try:
            return obj.assigned_to.id if obj.assigned_to else None
        except Exception:
            return None

    def validate_priority(self, value):
        return normalize_priority(value)

    def validate_status(self, value):
        return normalize_status(value)

    def _resolve_defect_type(self, instance, defect_type_name):
        """Get-or-create DefectType from a name string."""
        if not defect_type_name:
            return
        dt, _ = DefectType.objects.get_or_create(
            tenant_id=instance.tenant_id,
            name=defect_type_name.strip(),
            defaults={'category': 'General'}
        )
        instance.defect_type = dt
        instance.save(update_fields=['defect_type'])

    def create(self, validated_data):
        defect_type_name = validated_data.pop('defect_type_input', None)
        instance = super().create(validated_data)
        self._resolve_defect_type(instance, defect_type_name)
        return instance

    def update(self, instance, validated_data):
        defect_type_name = validated_data.pop('defect_type_input', None)
        instance = super().update(instance, validated_data)
        self._resolve_defect_type(instance, defect_type_name)
        return instance


# Spare Part 

class SparePartSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)

    class Meta:
        model = SparePart
        fields = [
            'id', 'name', 'part_number', 'stock_quantity',
            'unit_cost', 'vendor', 'vendor_name', 'is_active'
        ]
