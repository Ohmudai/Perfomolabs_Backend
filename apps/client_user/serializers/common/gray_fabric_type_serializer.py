from rest_framework import serializers
from apps.client_user.models.Common.gray_fabric_type import GrayFabricTypeMas

class GrayFabricTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrayFabricTypeMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    