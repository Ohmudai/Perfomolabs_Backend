from rest_framework import serializers


class UnifiedLoginSerializer(serializers.Serializer):
    """
    Unified login serializer for all user types.
    Both admin and user have the same credential requirements.
    """
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)
