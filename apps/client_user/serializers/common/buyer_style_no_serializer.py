from rest_framework import serializers
from apps.client_user.models.Common.buyer_style_no import BuyerStyleNoMas

class BuyerStyleNoSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyerStyleNoMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    