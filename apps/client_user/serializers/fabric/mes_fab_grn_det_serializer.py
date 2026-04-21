from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet


class MesFabricGrnDetSerializer(serializers.ModelSerializer):    
    id = serializers.IntegerField(required=False)

    fab_width = serializers.CharField(source='grn.fab_width', read_only=True)
    lot_no = serializers.CharField(source='grn.lot_no', read_only=True)

    style_no = serializers.CharField(source='grn.style_id.style_no', read_only=True)
    grn_party = serializers.CharField(source='grn.party_id.name', read_only=True)
    fab_type = serializers.CharField(source='grn.fab_type_id.name', read_only=True)
    fab_name = serializers.CharField(source='grn.fab_id.name', read_only=True)
    fab_color = serializers.CharField(source='grn.fab_color_id.name', read_only=True)
    uom_name = serializers.CharField(source='grn.uom_id.name', read_only=True)
    fab_mill = serializers.CharField(source='grn.mill_id.name', read_only=True)


    class Meta:
        model = MesFabricGrnDet
        fields = [
            'id', 'roll_no', 'roll_wt', 'than_no',
            'style_no', 'grn_party', 'fab_type',
            'fab_name', 'fab_color', 'uom_name', 'fab_mill','fab_width','lot_no'
        ]