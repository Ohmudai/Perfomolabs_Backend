from rest_framework import serializers
from apps.client_user.models.Common.style_type import StyleTypeMas

class StyleTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StyleTypeMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    