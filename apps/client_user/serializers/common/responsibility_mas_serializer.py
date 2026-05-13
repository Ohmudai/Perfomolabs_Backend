# apps/client_user/serializers/Common/responsibility_mas.py

from rest_framework import serializers
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas


class ResponsibilitySerializer(serializers.ModelSerializer):
    class Meta:
        model  = ResponsibilityMas
        fields = [
            'id', 'name', 'status', 'instant_activity', 'no_instant_tasks',
            'created_time', 'updated_time', 'created_by', 'updated_by',
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        instance = self.instance
        errors   = {}

        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = ResponsibilityMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Responsibility with this Name already exists.'

        no_instant_tasks = data.get('no_instant_tasks')
        if no_instant_tasks is not None and no_instant_tasks < 0:
            errors['no_instant_tasks'] = 'no_instant_tasks cannot be negative.'

        if errors:
            raise serializers.ValidationError(errors)

        return data