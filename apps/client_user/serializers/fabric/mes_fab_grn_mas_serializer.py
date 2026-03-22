from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnMasSerializer(serializers.ModelSerializer):
    items = MesFabricGrnDetSerializer(many=True, read_only=True)

    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'fab_po_id', 'grn_no','p_dc_no', 'lot_no', 'no_of_rolls', 'total_qty','items']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        fab_po = MesFabricGrnMas.objects.create(**validated_data)

        for item in items_data:
            MesFabricGrnDet.objects.create(fab_po=fab_po, **item)

        return fab_po