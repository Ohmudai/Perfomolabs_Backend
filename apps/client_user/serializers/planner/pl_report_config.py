from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_report_config import PlReportConfigModel


class PlReportConfigSerializer(serializers.ModelSerializer):

    class Meta:
        model = PlReportConfigModel
        fields = "__all__"

    def create(self, validated_data):
        
        config = PlReportConfigModel.objects.create(**validated_data)        
     
        return config
    

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance