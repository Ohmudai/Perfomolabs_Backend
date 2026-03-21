from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnMasSerializer(serializers.ModelSerializer):
    items = MesFabricGrnDetSerializer(many=True, read_only=True)

    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'fab_po_id', 'lot_no', 'no_of_rolls', 'total_qty','items']