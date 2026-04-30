from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_markers import MesCuttingLotPlanMarkers
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_sizes import MesCuttingLotPlanMarkerSizes

from apps.client_user.serializers.fabric.mes_cutting_lot_plan_marker_layers_serializer import MesCuttingLotPlanMarkerLayerSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_marker_sizes_serializer import MesCuttingLotPlanMarkerSizeSerializer

from apps.client_user.services.raw_query_service import RawQueryService

 
class MesCuttingLotPlanMarkerGetSerializer(serializers.ModelSerializer): 

    marker_name = serializers.CharField(
        source='marker_id.marker_name',
        read_only=True
    )

    marker_qty = serializers.CharField(
        source='marker_id.total',
        read_only=True
    )
   
    size_list = serializers.SerializerMethodField()
        

    lay_details = MesCuttingLotPlanMarkerLayerSerializer(
        source='mescuttinglotplanmarkerlayers_set',
        many=True,
        read_only=True
    )

    class Meta:
        model = MesCuttingLotPlanMarkers
        fields = ['id', 'marker_plies', 'balance_plies','marker_name','marker_qty', 'exces_plies', 'lay_count',  'marker_id', 'size_list','lay_details' ]


    def get_size_list(self, obj):
       
        qty_qs = obj.mescuttinglotplanmarkersizes_set.all()

        serializer = MesCuttingLotPlanMarkerSizeSerializer(qty_qs, many=True)

        data = serializer.data


        for item in data:
           
            SizeQ = "select size_id, qty as marker_qty from mes_cutting_marker_sizes where marker_id = %s and size_id = %s;"

 
            ord_data = RawQueryService.fetch_all(SizeQ, [obj.marker_id.id,item['size_id']])

            row = ord_data[0] if ord_data else {'marker_qty': 0}

            item['marker_qty'] = row['marker_qty']
            # item['cut_ord_qty'] = row['cut_ord_qty']
        
        
    

        return data
