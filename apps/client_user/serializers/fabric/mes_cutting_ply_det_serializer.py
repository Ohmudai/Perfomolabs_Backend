from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_ply_det import MesCuttingPlyDetModel
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet

from apps.client_user.serializers.fabric.mes_cutting_ply_sizes_serializer import MesCuttingPlySizeSerializer


class MesCuttingPlyDetSerializer(serializers.ModelSerializer):    
        
    size_list = MesCuttingPlySizeSerializer(many=True, required=False)    
    id = serializers.IntegerField(required=False)   
    pre_total_fab_required = serializers.FloatField(required=False, write_only=True)

    class Meta:
        model = MesCuttingPlyDetModel
        fields = ['id', 'ley_length', 'total_plies', 'cut_plan_qty','total_fab_required', 'created_by', 'created_at', 'updated_by', 'updated_at', 'marker_id', 'ply_mas_id', 'size_list','pre_total_fab_required', 'eff', 'ley_length_shrink', 'ley_width_shrink', 'pli_perc'] 