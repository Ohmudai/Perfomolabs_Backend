from rest_framework import serializers
from apps.maintanance.models import (
    ChecklistExecution, ChecklistExecutionItem, ChecklistFaultHistory,
    Asset, ChecklistMaster, TechnicianMaster
)
from core.models import User


class ChecklistExecutionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChecklistExecutionItem
        fields = ['id', 'checklist_item', 'is_completed', 'item_remarks', 'completed_at']


class ChecklistFaultHistorySerializer(serializers.ModelSerializer):
    resolved_by_name = serializers.CharField(source='resolved_by.name', read_only=True, default=None)

    class Meta:
        model = ChecklistFaultHistory
        fields = [
            'id', 'fault_title', 'fault_description', 'breakdown_date',
            'resolution_action', 'downtime_duration', 'resolved_by', 'resolved_by_name'
        ]


class ChecklistExecutionSerializer(serializers.ModelSerializer):
    # Read-only resolved fields
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    asset_tag = serializers.CharField(source='asset.asset_tag', read_only=True)
    location_name = serializers.CharField(source='asset.location.name', read_only=True, default=None)
    department_name = serializers.CharField(source='asset.department.name', read_only=True, default=None)
    category_name = serializers.CharField(source='asset.category.name', read_only=True, default=None)
    model_name = serializers.CharField(source='asset.model.model_name', read_only=True, default=None)
    technician_name = serializers.CharField(source='technician.name', read_only=True, default=None)
    checklist_master_name = serializers.CharField(source='checklist_master.name', read_only=True, default=None)

    # Write-only FK mapping inputs
    asset_id = serializers.PrimaryKeyRelatedField(
        queryset=Asset.objects.filter(deleted_at__isnull=True),
        source='asset',
        write_only=True
    )
    checklist_master_id = serializers.PrimaryKeyRelatedField(
        queryset=ChecklistMaster.objects.filter(deleted_at__isnull=True),
        source='checklist_master',
        write_only=True,
        required=False,
        allow_null=True
    )
    technician_id = serializers.PrimaryKeyRelatedField(
        queryset=TechnicianMaster.objects.filter(deleted_at__isnull=True),
        source='technician',
        write_only=True,
        required=False,
        allow_null=True
    )

    # Nested fields
    items = ChecklistExecutionItemSerializer(many=True, required=False)
    fault_history = ChecklistFaultHistorySerializer(many=True, required=False)

    class Meta:
        model = ChecklistExecution
        fields = [
            'id', 'checklist_execution_id',
            'asset', 'asset_id', 'asset_name', 'asset_tag', 'location_name', 'department_name', 'category_name', 'model_name',
            'checklist_master', 'checklist_master_id', 'checklist_master_name',
            'technician', 'technician_id', 'technician_name',
            'scheduled_date', 'maintenance_date', 'next_maintenance_date',
            'priority', 'status', 'observations', 'remarks', 'faults_identified', 'recommended_actions',
            'is_active', 'created_at', 'updated_at',
            'items', 'fault_history'
        ]
        read_only_fields = ['id', 'checklist_execution_id', 'asset', 'checklist_master', 'technician', 'created_at', 'updated_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        faults_data = validated_data.pop('fault_history', [])
        
        # Save main execution object
        execution = ChecklistExecution.objects.create(**validated_data)
        
        # Save nested items
        for item in items_data:
            ChecklistExecutionItem.objects.create(
                tenant=execution.tenant,
                checklist_execution=execution,
                **item
            )
            
        # Save nested faults
        for fault in faults_data:
            ChecklistFaultHistory.objects.create(
                tenant=execution.tenant,
                checklist_execution=execution,
                **fault
            )
            
        return execution

    def update(self, instance, validated_data):
        items_data = validated_data.pop('items', None)
        faults_data = validated_data.pop('fault_history', None)
        
        # Update main execution object fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update nested items if provided
        if items_data is not None:
            # For simplicity, replace/re-create or update by matching checklist_item name
            instance.items.all().delete()
            for item in items_data:
                ChecklistExecutionItem.objects.create(
                    tenant=instance.tenant,
                    checklist_execution=instance,
                    **item
                )
                
        # Update nested faults if provided
        if faults_data is not None:
            instance.fault_history.all().delete()
            for fault in faults_data:
                ChecklistFaultHistory.objects.create(
                    tenant=instance.tenant,
                    checklist_execution=instance,
                    **fault
                )
                
        return instance
