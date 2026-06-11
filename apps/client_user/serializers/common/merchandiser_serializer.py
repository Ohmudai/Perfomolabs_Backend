from rest_framework import serializers
from rest_framework import serializers
from apps.client_user.models.Common.merchandiser_mas import MerchantMas

class MerchantMasSerializer(serializers.ModelSerializer):

    


    class Meta:
        model = MerchantMas
        fields = [ 'id', 'name', 'status', 'created_time', 'updated_time','created_by', 'updated_by']
        
        read_only_fields = ['id', 'created_time', 'updated_time']

    