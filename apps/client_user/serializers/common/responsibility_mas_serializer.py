# apps/client_user/serializers/Common/responsibility_mas.py

from rest_framework import serializers
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas


class ResponsibilitySerializer(serializers.ModelSerializer):
    class Meta:
        model  = ResponsibilityMas
        fields = [
            'id', 'name', 'status', 
            'created_time', 'updated_time', 'created_by', 'updated_by',
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

      