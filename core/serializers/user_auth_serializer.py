from rest_framework import serializers
from core.models import (Department)
from core.models.user.users import (User)

class UserLoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)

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
    
    
class DepartmentSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = Department
        fields = [
            'id', 'company', 'company_name', 'name', 'code',
            'cost_center_code', 'description', 'is_active'
        ]


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['user_id', 'username', 'first_name', 'last_name', 'email', 'phone_number', 'full_name', 'status_id', 'tenant_id', 'department_id', 'designation','employee_id']

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()
