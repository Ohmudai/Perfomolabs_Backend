from rest_framework import serializers
from core.models import ConnectionAuthModel

class ConnectionAuthSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectionAuthModel
        fields = "__all__"