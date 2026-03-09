from rest_framework import serializers
from apps.client_user.models.fabric.fabric_godown_mas import MesFabricGodownMas

class FabricGodownMasSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesFabricGodownMas
        fields = "__all__"