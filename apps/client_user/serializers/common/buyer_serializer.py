from rest_framework import serializers
from apps.client_user.models.Common.buyer import BuyerMas

class BuyerSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyerMas
        fields = [
            'id', 'name', 'cmp_ids', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by', 'session_id'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']
        extra_kwargs = {
            'session_id': {'required': False},
            'cmp_ids': {'required': False},
        }

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate Buyer Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = BuyerMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Buyer with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data