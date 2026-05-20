"""
Maintenance Scheduler Serializers
===================================
Follows the exact same conventions as maintenance_serializers.py:
  - ModelSerializer with explicit field lists
  - SerializerMethodField for computed / nested read data
  - Separate write-only helpers where needed
"""

from rest_framework import serializers
from django.utils import timezone

from apps.maintanance.models import (
    MaintenanceSchedule,
    ScheduleLog,
    Asset,
    TechnicianMaster,
    DefectType,
)
from apps.maintanance.services.schedule_service import calculate_next_due_date


# ── Supporting read serializers ────────────────────────────────────────────────

class ScheduleAssetSerializer(serializers.ModelSerializer):
    """Lightweight asset representation for schedule context."""
    class Meta:
        model = Asset
        fields = ['id', 'asset_tag', 'name', 'serial_number', 'status']


class ScheduleTechnicianSerializer(serializers.ModelSerializer):
    class Meta:
        model = TechnicianMaster
        fields = ['id', 'name', 'type', 'availability_status']


# ── MaintenanceSchedule Serializer ─────────────────────────────────────────────

class MaintenanceScheduleSerializer(serializers.ModelSerializer):
    # ── Read-only enriched fields ───────────────────────────────────────────
    asset_details = ScheduleAssetSerializer(source='asset', read_only=True)
    technician_details = ScheduleTechnicianSerializer(
        source='assigned_technician', read_only=True
    )
    defect_type_name = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()

    # ── Write-only FK inputs ────────────────────────────────────────────────
    asset_id = serializers.PrimaryKeyRelatedField(
        queryset=Asset.objects.filter(deleted_at__isnull=True),
        source='asset',
        write_only=True,
    )
    technician_id = serializers.PrimaryKeyRelatedField(
        queryset=TechnicianMaster.objects.filter(is_active=True, deleted_at__isnull=True),
        source='assigned_technician',
        write_only=True,
        required=False,
        allow_null=True,
    )
    defect_type_id = serializers.PrimaryKeyRelatedField(
        queryset=DefectType.objects.filter(is_active=True),
        source='defect_type',
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = MaintenanceSchedule
        fields = [
            'id',
            # Asset
            'asset', 'asset_id', 'asset_details',
            # Frequency & dates
            'frequency', 'next_due_date', 'last_run_date',
            # Status
            'status', 'is_overdue',
            # Optional configuration
            'defect_type', 'defect_type_id', 'defect_type_name',
            'description',
            'assigned_technician', 'technician_id', 'technician_details',
            'priority',
            # Timestamps
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'asset', 'assigned_technician', 'defect_type',
            'last_run_date', 'created_at', 'updated_at',
        ]

    def get_defect_type_name(self, obj):
        return obj.defect_type.name if obj.defect_type else None

    def get_is_overdue(self, obj):
        """Computed overdue flag — avoids introducing a new status choice."""
        if obj.status != 'Active':
            return False
        return obj.next_due_date < timezone.now()

    def validate_frequency(self, value):
        valid = {c[0] for c in MaintenanceSchedule.FREQUENCY_CHOICES}
        if value.lower() not in valid:
            raise serializers.ValidationError(
                f"Invalid frequency '{value}'. Valid values: {sorted(valid)}"
            )
        return value.lower()

    def validate(self, attrs):
        # Duplicate-schedule guard: same asset + same frequency + Active
        request = self.context.get('request')
        if request and request.method == 'POST':
            asset = attrs.get('asset')
            frequency = attrs.get('frequency')
            tenant = request.user.tenant if hasattr(request.user, 'tenant') else None
            if asset and frequency and tenant:
                exists = MaintenanceSchedule.objects.filter(
                    tenant=tenant,
                    asset=asset,
                    frequency=frequency,
                    status='Active',
                    deleted_at__isnull=True,
                ).exists()
                if exists:
                    raise serializers.ValidationError(
                        f"An active '{frequency}' schedule already exists for "
                        f"asset '{asset.asset_tag}'. "
                        "Deactivate the existing schedule before creating a new one."
                    )
        return attrs

    def create(self, validated_data):
        # Auto-calculate next_due_date from frequency if not explicitly provided
        if 'next_due_date' not in validated_data:
            validated_data['next_due_date'] = calculate_next_due_date(
                validated_data['frequency']
            )
        return super().create(validated_data)


# ── ScheduleLog Serializer ─────────────────────────────────────────────────────

class ScheduleLogSerializer(serializers.ModelSerializer):
    schedule_id = serializers.IntegerField(source='schedule.id', read_only=True)
    asset_tag = serializers.SerializerMethodField()
    generated_request_number = serializers.SerializerMethodField()

    class Meta:
        model = ScheduleLog
        fields = [
            'id',
            'schedule_id',
            'asset_tag',
            'generated_request', 'generated_request_number',
            'run_date', 'status',
            'error_message', 'remarks',
            'created_at',
        ]
        read_only_fields = ['created_at']

    def get_asset_tag(self, obj):
        try:
            return obj.schedule.asset.asset_tag
        except Exception:
            return None

    def get_generated_request_number(self, obj):
        try:
            return obj.generated_request.request_number if obj.generated_request else None
        except Exception:
            return None
