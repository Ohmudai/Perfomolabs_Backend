from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_sizes import MesCuttingLotPlanSizes


class MesCuttingLotPlanSizeSerializer(serializers.ModelSerializer):    
        
    id = serializers.IntegerField(required=False)   
    
    class Meta:
        model = MesCuttingLotPlanSizes
       
        fields = ['id', 'lot_plan_qty',  'lot_plan_mas_id', 'size_id']