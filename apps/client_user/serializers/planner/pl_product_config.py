from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_product_config import PlProductConfigModel

class ProductConfigSerializer(serializers.ModelSerializer):


    class Meta:
        model = PlProductConfigModel
        fields = ['id', 'ie_user_ids', 'planner_user_ids', 'created_by', 'created_at', 'updated_by', 'updated_at', 'fho_activity', 'grey_booking_activity', 'preprod_last_activity', 'tenant']


    def create(self, validated_data):
        
        config = PlProductConfigModel.objects.create(**validated_data)        
     
        return config
    

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance