from rest_framework import serializers
from core.models.user.users import User

class ClientUserListSerializer(serializers.ModelSerializer):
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