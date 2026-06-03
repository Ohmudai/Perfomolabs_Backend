from rest_framework import serializers
from apps.client_user.models.Common.buyer_dept import BuyerDeptMas

class BuyerDeptSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyerDeptMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    