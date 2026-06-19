from rest_framework import serializers

from core.models.combinedActivityLog import CombinedActivityLog

class CombinedActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CombinedActivityLog
        fields = "__all__"