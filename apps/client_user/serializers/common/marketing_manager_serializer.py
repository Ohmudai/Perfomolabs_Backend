from rest_framework import serializers
from rest_framework import serializers
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas

class MarketingManagerSerializer(serializers.ModelSerializer):

    users_id = serializers.CharField(
        source='users.user_id',
        read_only=True 
    )

    class Meta:
        model = MarketingManagerMas
        fields = [
            'id', 'name', 'users','status', 'created_time', 'updated_time',
            'created_by', 'updated_by','users_id'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate MarketingManager Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = MarketingManagerMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Marketing Manager with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data