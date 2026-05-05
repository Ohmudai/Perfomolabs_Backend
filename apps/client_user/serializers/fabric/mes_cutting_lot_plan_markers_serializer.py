from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_markers import MesCuttingLotPlanMarkers

from apps.client_user.serializers.fabric.mes_cutting_lot_plan_marker_layers_serializer import MesCuttingLotPlanMarkerLayerSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_marker_sizes_serializer import MesCuttingLotPlanMarkerSizeSerializer

 
class MesCuttingLotPlanMarkerSerializer(serializers.ModelSerializer):    
    
    id = serializers.IntegerField(required=False)        
    size_list = MesCuttingLotPlanMarkerSizeSerializer(many=True, required=False)    
    lay_details = MesCuttingLotPlanMarkerLayerSerializer(many=True, required=False)    

    class Meta:
        model = MesCuttingLotPlanMarkers
        fields = ['id', 'marker_plies', 'balance_plies', 'exces_plies', 'lay_count',  'marker_id', 'size_list','lay_details' ]
