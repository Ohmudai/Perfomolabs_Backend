from rest_framework import serializers
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry


class EmblishCapacityEntrySerializer(serializers.ModelSerializer):

    class Meta:
        model = MesEmblishCapacityEntry
        fields = "__all__"
