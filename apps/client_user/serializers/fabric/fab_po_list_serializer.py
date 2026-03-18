from rest_framework import serializers
from apps.client_user.models.fabric.fab_po_list import FabPoList

class FabricPoListSerializer(serializers.ModelSerializer):

    class Meta:
        model = FabPoList
        fields = "__all__"