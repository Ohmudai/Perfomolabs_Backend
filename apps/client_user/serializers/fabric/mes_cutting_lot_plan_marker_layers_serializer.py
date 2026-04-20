from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_ply_det import MesCuttingPlyDetModel
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet

from apps.client_user.serializers.fabric.mes_cutting_ply_sizes_serializer import MesCuttingPlySizeSerializer


class MesCuttingLotPlanMarkerSizeSerializer(serializers.ModelSerializer):    

    class Meta:
        model = MesCuttingPlyDetModel
        fields = ['id', 'lay_no', 'planned_plies', 'created_time', 'updated_time', 'created_by', 'updated_by', 'lot_plan_marker_id', 'lot_plan_mas_id'] 