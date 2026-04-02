from rest_framework import serializers
from apps.client_user.models.Common.uom import UomMas


class UomSerializer(serializers.ModelSerializer):
    status = serializers.BooleanField(source='is_active', required=False)

    class Meta:
        model = UomMas
        fields = [
            'id', 'name', 'decimal', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate UOM Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = UomMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'UOM with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data
