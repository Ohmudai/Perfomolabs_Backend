from rest_framework import serializers
from apps.client_user.models.Common.size import SizeMas


class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SizeMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate Size Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = SizeMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Size with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data
