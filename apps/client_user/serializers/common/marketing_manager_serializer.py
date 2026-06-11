from rest_framework import serializers
from rest_framework import serializers
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas

class MarketingManagerSerializer(serializers.ModelSerializer):


    class Meta:
        model = MarketingManagerMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

  