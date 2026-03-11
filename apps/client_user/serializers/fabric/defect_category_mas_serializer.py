from rest_framework import serializers
from apps.client_user.models.fabric.defect_category_mas import MesDefectCategoryMas

class DefectCategoryMasSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesDefectCategoryMas
        fields = "__all__"