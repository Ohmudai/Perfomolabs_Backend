from rest_framework import serializers
from apps.client_user.models.Common.sizegroup import SizeGroupMas


class SizeGroupSerializer(serializers.ModelSerializer):

    class Meta:
        model  = SizeGroupMas
        fields = [
            'id', 'name', 'sizes', 'status',
            'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']
        extra_kwargs = {
            'sizes'     : {'required': False, 'allow_blank': True},
            'created_by': {'required': False, 'allow_blank': True},
            'updated_by': {'required': False, 'allow_blank': True},
        }

    