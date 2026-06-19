from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_product_config import PlProductConfigModel

class ProductConfigSerializer(serializers.ModelSerializer):


    first_src = serializers.SerializerMethodField()

    class Meta:
        model = PlProductConfigModel
        fields = ['id', 'ie_user_ids', 'fabric_dept_activity','mm_dept_activity','pattern_dept_activity','sampling_dept_activity','planner_user_ids', 'created_by', 'created_at', 'updated_by', 'updated_at', 'fho_activity', 'grey_booking_activity', 'tna_first_scr_activity','preprod_last_activity', 'tenant','first_src']

    def get_first_src(self,obj) :

        k = {}
        k['name'] = obj.tna_first_scr_activity.name
        k['value'] = obj.tna_first_scr_activity.id

        return k
        
        

    def create(self, validated_data):
        
        config = PlProductConfigModel.objects.create(**validated_data)        
     
        return config
    

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance