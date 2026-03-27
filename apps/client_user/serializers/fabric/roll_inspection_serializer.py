from rest_framework import serializers
from apps.client_user.models.fabric.roll_inspection import RollInspection

class RollInspectionSerializer(serializers.ModelSerializer):

    class Meta:
        model = RollInspection
        fields = "__all__"