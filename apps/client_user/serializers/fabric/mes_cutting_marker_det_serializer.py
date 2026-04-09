from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet

from apps.client_user.serializers.fabric.mes_cutting_marker_det_sizes__serializer import MesCuttingMarkerSizesSerializer



class MesCuttingMarkerDetSerializer(serializers.ModelSerializer):    
    
    size_list = MesCuttingMarkerSizesSerializer(many=True, required=False)    
    id = serializers.IntegerField(required=False)    
    pre_total_fab_required = serializers.FloatField(required=False)

    class Meta:
        model = MesCuttingMarkerDet
        fields = ['id', 'marker_name', 'total', 'cons', 'ley_length', 'marker_mas_id', 'total_fab_required', 'total_plies', 'pre_total_fab_required','size_list'] 