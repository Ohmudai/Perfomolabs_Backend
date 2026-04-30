from rest_framework import serializers
from core.models.module import Module


class ModuleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Module
        fields = [
            "id",
            "name",
            "code",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_code(self, value):
        return value.upper()