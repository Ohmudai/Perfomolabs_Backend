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

  