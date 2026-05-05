from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas
from apps.client_user.models.fabric.mes_cutting_lot_plan_markers import MesCuttingLotPlanMarkers

from apps.client_user.serializers.fabric.mes_cutting_lot_plan_sizes_serializer import MesCuttingLotPlanSizeSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_markers_serializer import MesCuttingLotPlanMarkerSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_marker_get_serializer import MesCuttingLotPlanMarkerGetSerializer

from apps.client_user.services.marker_service import get_header_sizes
from apps.client_user.services.raw_query_service import RawQueryService
from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_issue_mas import MesCuttingFabricIssueMasModel

class MesCuttingLotPlanMasGetSerializer(serializers.ModelSerializer):

    header_sizes = serializers.SerializerMethodField()
    qty_details = serializers.SerializerMethodField()
    marker_list = serializers.SerializerMethodField()

    total_plies = serializers.SerializerMethodField()
    fab_req_qty = serializers.SerializerMethodField()
    avg_cons = serializers.SerializerMethodField()
    per_pcs_ply = serializers.SerializerMethodField()

    
    issue_id = serializers.PrimaryKeyRelatedField(
        queryset=MesCuttingFabricIssueMasModel.objects.all(),
        source='fab_issue'
    ) 


    fabric_color = serializers.CharField(
        source='fabric_color_id.name',
        read_only=True 
    )

    class Meta:
        model = MesCuttingLotPlanMas
        fields = [
            'id', 'plan_date', 'issue_id', 'fab_plan_qty','po_ids',
            'can_cut_qty', 'fabric_color_id', 'fabric_id',
            'gmt_color_id', 'plan_id', 'style_id', 'total_plies', 'fab_req_qty' ,'avg_cons', 'per_pcs_ply',
            'max_plies', 'part_id', 'plies_cnt_perc','fabric_color',
            'req_total_plies', 'qty_details', 'marker_list','header_sizes',
        ]


    def get_header_sizes(self, obj):
        
        return get_header_sizes(obj.po_ids,obj.gmt_color_id.id)
    

    def get_qty_details(self, obj):
       
        po_ids_list =  list(map(int, obj.po_ids.split(',')))

        qty_qs = obj.mescuttinglotplansizes_set.all()

        serializer = MesCuttingLotPlanSizeSerializer(qty_qs, many=True)

        data = serializer.data


        for item in data:
           
            query  = "select size_id, sum(qty) as qty, sum(qty) as cut_ord_qty from cbr_po_sizewise where po_id IN %s and color_id = %s and size_id = %s;"
 
            ord_data = RawQueryService.fetch_all(query, [tuple(po_ids_list), obj.gmt_color_id.id,item['size_id']])

            row  = ord_data[0]

            item['qty'] = row['qty']
            item['cut_ord_qty'] = row['cut_ord_qty']
        
        
        qty_total = 0

        for qt in data :

            qty_total += qt['cut_ord_qty']

        total = {}
        total['size_name'] = "Total"
        data.append({ 'size_id' : None , 'qty' : qty_total , 'cut_ord_qty' : qty_total, 'lot_plan_qty' : obj.can_cut_qty})

        for qtd in data :
            qtd['perc'] = round(qtd['cut_ord_qty'] / qty_total * 100,2)

        return data
               
  

    def get_ply_data(self, obj):
        return MesCuttingPlyMasModel.objects.filter(
            plan_id=obj.plan_id,
            style_id=obj.style_id,
            gmt_color_id=obj.gmt_color_id.id,
            fabric_id=obj.fabric_id.id,
            part_id=obj.part_id
        ).first()
    

    def get_total_plies(self, obj):
        ply = self.get_ply_data(obj)
        return ply.total_plies if ply else None

    def get_fab_req_qty(self, obj):
        ply = self.get_ply_data(obj)
        return ply.fab_req_qty if ply else None

    def get_avg_cons(self, obj):
        ply = self.get_ply_data(obj)
        return ply.avg_cons if ply else None

    def get_per_pcs_ply(self, obj):
        ply = self.get_ply_data(obj)
        return ply.per_pcs_ply if ply else None
    
    def get_marker_list(self, obj) :
        ply = self.get_ply_data(obj)

        markers = obj.mescuttinglotplanmarkers_set.all()

        serializer = MesCuttingLotPlanMarkerGetSerializer(markers, many=True)

        data = serializer.data

        for item in data:
           
            query  = "select pli_perc, marker_id from mes_cutting_ply_det where ply_mas_id = %s and marker_id = %s"
 
            ord_data = RawQueryService.fetch_all(query, [ply.id,item['marker_id']])

            row  = ord_data[0]

            item['pli_perc'] = row['pli_perc']

        return data
        

        