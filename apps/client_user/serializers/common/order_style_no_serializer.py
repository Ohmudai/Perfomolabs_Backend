from rest_framework import serializers
from apps.client_user.models.Common.order_style_no import OrderStyleNoMas

class OrderStyleNoSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStyleNoMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

   