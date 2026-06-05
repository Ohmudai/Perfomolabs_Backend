from rest_framework import serializers
from core.models import ConnectionAuthModel
from core.models.api_management import ApiConfigModel

class ConnectionAuthSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectionAuthModel
        fields = "__all__"



class ApiListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiConfigModel
        fields = "__all__"