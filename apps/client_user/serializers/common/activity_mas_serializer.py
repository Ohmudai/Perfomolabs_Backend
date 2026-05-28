# apps/client_user/serializers/Common/activity_mas.py

from rest_framework import serializers
from apps.client_user.models.Common.activity_mas import ActivityMas


class ActivitySerializer(serializers.ModelSerializer):

    # read-only nested field to show responsibility name in list
    responsible_name = serializers.CharField(
        source='responsible_id.name',
        read_only=True
    )

    class Meta:
        model  = ActivityMas
        fields = [
            'id',
            'name',
            'responsible_id',
            'responsible_name',
            'type',
            'sourcing_type',
            'approval',
            'activity_type',
            'key_activity',
            'activity_behavior',
            'instant_activity',
            'clr_wise_activity',
            'plan_days_edit_flg',
            'qty_required_on_scan',
            'status',
            'user',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
        ]
        read_only_fields = ['id', 'created_time','created_by','updated_by', 'updated_time', 'responsible_name']

    def validate(self, data):
        instance = self.instance
        errors   = {}

        # duplicate name check
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = ActivityMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Activity with this Name already exists.'

        # sourcing_type required when type == sourcing
        if data.get('type') == 'sourcing' and not data.get('sourcing_type'):
            errors['sourcing_type'] = 'Sourcing Type is required when Type is Sourcing.'

        # approval required when type == pre_production
        if data.get('type') == 'pre_production' and not data.get('approval'):
            errors['approval'] = 'Approval is required when Type is Pre Production.'

        if errors:
            raise serializers.ValidationError(errors)

        return data