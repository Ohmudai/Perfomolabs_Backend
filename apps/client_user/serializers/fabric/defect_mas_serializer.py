from rest_framework import serializers
from apps.client_user.models.fabric.defect_mas import MesDefectMas

class DefectMasSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesDefectMas
        fields = "__all__"