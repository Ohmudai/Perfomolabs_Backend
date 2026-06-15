from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails

class CbrPoListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CbrPoDetails
        fields = "__all__"