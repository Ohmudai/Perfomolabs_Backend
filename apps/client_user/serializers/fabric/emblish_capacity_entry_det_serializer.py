from rest_framework import serializers
from apps.client_user.models.fabric.emblish_capacity_entry_det import MesEmblishCapacityEntryDet


class EmblishCapacityEntryDetSerializer(serializers.ModelSerializer):
    emblish_mas_name = serializers.CharField(source='emblish_mas.name', read_only=True)
    capacity_entry_month = serializers.DateField(source='capacity_entry.month', read_only=True)

    class Meta:
        model = MesEmblishCapacityEntryDet
        fields = "__all__"
