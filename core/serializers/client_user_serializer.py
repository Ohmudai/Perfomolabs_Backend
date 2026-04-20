from rest_framework import serializers
from core.models.user.users import User
from core.models import User

class ClientUserListSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "user_id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "role",
            "department",
            "is_active",
            "created_at"
        ]
        
    def get_role(self, obj):
        if obj.role:
            return obj.role.name
        return ""
    
class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "user_id",
            "username",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "designation",
            "is_active"
        ]

    def validate_email(self, value):
        user = self.instance

        if User.objects.filter(email=value).exclude(user_id=user.user_id).exists():
            raise serializers.ValidationError("Email already exists")

        return value
    
    