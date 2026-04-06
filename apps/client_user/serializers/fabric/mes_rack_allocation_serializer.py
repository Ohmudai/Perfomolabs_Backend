from rest_framework import serializers
from apps.client_user.models.fabric.mes_rack_allocation import MesRackAllocation

class MesRackAllocationSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesRackAllocation
        fields = "__all__"