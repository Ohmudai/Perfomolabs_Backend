from rest_framework import serializers
from apps.client_user.models.Common.buyer import BuyerMas

class BuyerSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyerMas
        fields = [
            'id', 'name', 'cmp_ids', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by', 'session_id'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']
        extra_kwargs = {
            'session_id': {'required': False},
            'cmp_ids': {'required': False},
        }

    