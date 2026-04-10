from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_ply_sizes import MesCuttingPlySizesModel

class MesCuttingPlySizeSerializer(serializers.ModelSerializer):    
    
    class Meta:
        model = MesCuttingPlySizesModel
        fields = ['id', 'cut_plan_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'ply_det_id', 'ply_mas_id', 'size_id'] 