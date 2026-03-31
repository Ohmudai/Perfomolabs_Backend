from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_marker_sizes import MesCuttingMarkerSizes


class MesCuttingMarkerSizesSerializer(serializers.ModelSerializer):    
    id = serializers.IntegerField(required=False)

    class Meta:
        model = MesCuttingMarkerSizes
        fields = ['id', 'size_id', 'qty'] 