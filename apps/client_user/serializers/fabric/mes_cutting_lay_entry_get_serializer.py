from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lay_entry_mas import MesCuttingLayEntryMasModel
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas


from apps.client_user.services.marker_service import get_header_sizes, get_marker_data
from apps.client_user.services.raw_query_service import RawQueryService

class MesCuttingLayEntryGetSerializer(serializers.ModelSerializer):

    # qty_details = serializers.SerializerMethodField()
    size_list = serializers.SerializerMethodField()

    # total_plies = serializers.SerializerMethodField()
    # fab_req_qty = serializers.SerializerMethodField()
    # avg_cons = serializers.SerializerMethodField()
    # per_pcs_ply = serializers.SerializerMethodField()

    
    
    style_no = serializers.CharField(source='style_id.style_no', read_only=True)
    garment_color = serializers.CharField(source='gmt_color_id.name', read_only=True)
    fabric_name = serializers.CharField(source='fabric_id.name', read_only=True)
    fab_color = serializers.CharField(source='fabric_color_id.name', read_only=True)
    layer_no = serializers.CharField(source='lot_plan_lay_id.lay_no', read_only=True)
    po_ids = serializers.CharField(source='plan_id.po_ids', read_only=True)

    
    lot_plan = serializers.PrimaryKeyRelatedField(
        queryset=MesCuttingLotPlanMas.objects.all(),
        source='lot_plan_id'
    ) 

    marker_mas_id = serializers.PrimaryKeyRelatedField(
        queryset=MesCuttingLotPlanMas.objects.all(),
        source='lot_plan_lay_id.lot_plan_marker_id.marker_id.marker_mas_id'
    ) 
    


    # fabric_color = serializers.CharField(
    #     source='fabric_color_id.name',
    #     read_only=True 
    # )

    class Meta:
        model = MesCuttingLayEntryMasModel
        fields = [
            'id', 'date', 'planned_plies','piece_per_bundle', 'total_issue', 'total_no_of_ply', 'total_used_bit', 'total_unused_bit', 'created_by', 'created_at', 'updated_by', 'updated_at', 'fab_color', 'fabric_name', 'garment_color', 'lot_plan', 'lot_plan_lay_id', 'plan_id', 'style_no','layer_no','po_ids','size_list','marker_mas_id','bundling_completed','fabric_color_id','gmt_color_id','gmt_color_id','part_id','style_id','fabric_id']


    
    def get_size_list(self, obj):
        
        
        sizeQ  = "select size_id, qty, (select name from size_mas where id = mes_cutting_marker_sizes.size_id) as size_name from mes_cutting_marker_sizes where marker_id = %s;"

        size_list = RawQueryService.fetch_all(sizeQ, [obj.lot_plan_lay_id.lot_plan_marker_id.marker_id])

        for size in size_list : 
            size['cutted_pieces'] = size['qty'] * obj.total_no_of_ply    

        return size_list
       
    
    

   