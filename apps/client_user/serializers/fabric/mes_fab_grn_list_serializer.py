from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnListSerializer(serializers.ModelSerializer):

    roll_count = serializers.IntegerField(source='roll_list.count', read_only=True)


    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'lot_no', 'no_of_rolls', 'total_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'grn_no', 'p_dc_no', 'grn_date', 'than_no', 'fab_color', 'fab_mill', 'fab_name', 'fab_type', 'fab_width', 'grn_party', 'po_date', 'po_no', 'style_no', 'uom','roll_count']
