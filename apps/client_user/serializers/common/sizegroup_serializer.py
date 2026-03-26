from rest_framework import serializers
from apps.client_user.models.Common.sizegroup import SizeGroupMas


class SizeGroupSerializer(serializers.ModelSerializer):
    size = serializers.CharField(source='size_id', required=False, allow_blank=True)

    class Meta:
        model = SizeGroupMas
        fields = [
            'id', 'name', 'size', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate Size Group Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = SizeGroupMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Size Group with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data
