from rest_framework import serializers
from apps.client_user.models.Common.company import CompanyMas


class CompanySerializer(serializers.ModelSerializer):
    address2 = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    pan_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    phone_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = CompanyMas
        fields = [
            'id', 'name', 'phone_no', 'address1', 'address2',
            'city', 'state', 'country', 'pan_no', 'gst_in',
            'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    

