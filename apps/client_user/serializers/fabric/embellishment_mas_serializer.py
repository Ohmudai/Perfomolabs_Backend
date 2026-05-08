from rest_framework import serializers
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas


class EmbellishmentMasSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesEmbellishmentMas
        fields = "__all__"
