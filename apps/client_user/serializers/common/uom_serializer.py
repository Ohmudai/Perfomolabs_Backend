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

   