from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnListSerializer(serializers.ModelSerializer):

    roll_count = serializers.IntegerField(source='roll_list.count', read_only=True)
    style_no = serializers.CharField(source='style_id.style_no', read_only=True)
    grn_party = serializers.CharField(source='party_id.name', read_only=True)
    fab_type = serializers.CharField(source='fab_type_id.name', read_only=True)
    fab_name = serializers.CharField(source='fab_id.name', read_only=True)
    fab_color = serializers.CharField(source='fab_color_id.name', read_only=True)
    uom_name = serializers.CharField(source='uom_id.name', read_only=True)
    fab_mill = serializers.CharField(source='mill_id.name', read_only=True)
    qc_status = serializers.CharField(read_only=True)


    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'lot_no', 'no_of_rolls', 'total_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'grn_no', 'p_dc_no', 'grn_date', 'than_no', 'fab_color', 'fab_mill', 'fab_name', 'fab_type', 'fab_width', 'grn_party', 'po_date', 'po_no', 'style_no', 'uom','roll_count',
                  
            'style_no',
            'grn_party',
            'fab_type',
            'fab_name',
            'fab_color',
            'uom_name',
            'fab_mill' ,
            'qc_status',
            'rack_allocation',
        ]
