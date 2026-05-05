from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_layers import MesCuttingLotPlanMarkerLayers
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet

from apps.client_user.serializers.fabric.mes_cutting_ply_sizes_serializer import MesCuttingPlySizeSerializer


class MesCuttingLotPlanMarkerLayerSerializer(serializers.ModelSerializer):    

    id = serializers.IntegerField(required=False)     
    class Meta:
        model = MesCuttingLotPlanMarkerLayers
        fields = ['id', 'lay_no', 'planned_plies'] 