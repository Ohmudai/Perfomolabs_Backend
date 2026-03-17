from rest_framework import serializers
import re


class UnifiedLoginSerializer(serializers.Serializer):
    """
    Unified login serializer for all user types (Admin & User).
    """

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate_email(self, value):
        # Sanitize email
        email = value.strip().lower()

        if not email:
            raise serializers.ValidationError("Email is required")

        return email

    def validate_password(self, value):
        password = value.strip()

        if not password:
            raise serializers.ValidationError("Password is required")

        # Basic password rule (do NOT over-enforce at login)
        if len(password) < 8:
            raise serializers.ValidationError(
                "Password must be at least 8 characters long"
            )

        return password

    def validate(self, data):
        # Reject unexpected fields (extra protection)
        allowed_fields = {"email", "password"}
        extra_fields = set(self.initial_data.keys()) - allowed_fields

        if extra_fields:
            raise serializers.ValidationError(
                f"Unexpected fields: {', '.join(extra_fields)}"
            )

        return data