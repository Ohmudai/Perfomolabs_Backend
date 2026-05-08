from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_sizes import MesCuttingLotPlanMarkerSizes

from apps.client_user.serializers.fabric.mes_cutting_ply_sizes_serializer import MesCuttingPlySizeSerializer


class MesCuttingLotPlanMarkerSizeSerializer(serializers.ModelSerializer):    

    id = serializers.IntegerField(required=False)     
    class Meta:
        model = MesCuttingLotPlanMarkerSizes
        fields = ['id', 'size_id', 'lot_plan_qty'] 