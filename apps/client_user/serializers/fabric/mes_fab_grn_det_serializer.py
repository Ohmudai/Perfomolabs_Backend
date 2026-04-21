from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet


class MesFabricGrnDetSerializer(serializers.ModelSerializer):    
    id = serializers.IntegerField(required=False)

    class Meta:
        model = MesFabricGrnDet
        fields = ['id', 'roll_no', 'roll_wt','than_no'] 