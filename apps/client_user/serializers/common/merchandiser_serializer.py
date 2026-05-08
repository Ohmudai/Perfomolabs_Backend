from rest_framework import serializers
from rest_framework import serializers
from apps.client_user.models.Common.merchandiser_mas import MerchantMas

class MerchantMasSerializer(serializers.ModelSerializer):

    
    users_id = serializers.CharField(
        source='users.user_id',
        read_only=True 
    )

    class Meta:
        model = MerchantMas
        fields = [ 'id', 'name', 'users','status', 'created_time', 'updated_time','created_by', 'updated_by', 'users_id']
        
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name."""
        instance = self.instance
        errors = {}

        # Check duplicate MerchantMas Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = MerchantMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Merchant with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data