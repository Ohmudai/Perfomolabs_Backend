from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_sizes import MesCuttingLotPlanSizes


class MesCuttingLotPlanSizeSerializer(serializers.ModelSerializer):    
        
    class Meta:
        model = MesCuttingLotPlanSizes
       
        fields = ['id', 'lot_plan_qty', 'created_time', 'updated_time', 'created_by', 'updated_by', 'lot_plan_mas_id', 'size_id']