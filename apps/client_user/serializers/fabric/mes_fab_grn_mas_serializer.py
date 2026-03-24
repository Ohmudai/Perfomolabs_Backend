from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnMasSerializer(serializers.ModelSerializer):

    roll_list = MesFabricGrnDetSerializer(many=True)

    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'fab_po_id', 'grn_no','p_dc_no', 'lot_no', 'no_of_rolls', 'total_qty','roll_list']

    def create(self, validated_data):

        print(validated_data)    

        items_data = validated_data.pop('roll_list', [])
        
        print(items_data)
        
        fab_po = MesFabricGrnMas.objects.create(**validated_data)

        for item in items_data:

            MesFabricGrnDet.objects.create(grn=fab_po, fab_po_id=fab_po.fab_po_id, **item)

        return fab_po