from rest_framework import serializers
from apps.client_user.models.Common.hsn import HsnMas


class HsnSerializer(serializers.ModelSerializer):
    session_id = serializers.CharField(required=False, allow_blank=True, default='')

    class Meta:
        model = HsnMas
        fields = [
            'id', 'name', 'hsn_code', 'igst_perc', 'cgst_perc', 'sgst_perc',
            'status', 'session_id', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

   
