from rest_framework import serializers
from apps.client_user.models.Common.fabric_type import FabricTypeMas

class FabricTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FabricTypeMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

   