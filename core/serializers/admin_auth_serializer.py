from rest_framework import serializers
from core.models import Role



class AdminLoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    role = serializers.SerializerMethodField()

    def validate_identifier(self, value):
        identifier = value.strip().lower()
        if not identifier:
            raise serializers.ValidationError("Identifier is required")
        return identifier

    def validate_password(self, value):
        password = value.strip()
        if not password:
            raise serializers.ValidationError("Password is required")
        if len(password) < 8:
            raise serializers.ValidationError(
                "Password must be at least 8 characters long"
            )
        return password

    def validate(self, data):
        allowed_fields = {"identifier", "password"}
        extra_fields = set(self.initial_data.keys()) - allowed_fields

        if extra_fields:
            raise serializers.ValidationError(
                f"Unexpected fields: {', '.join(extra_fields)}"
            )

        return data
    
    def get_role(self, obj):
        if obj.role:
            return obj.role.type
        return ""