from rest_framework import serializers
from core.models.admin.admin_users import AdminUser

class AdminUserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminUser
        fields = [
            'admin_user_id',
            'admin_uid',
            'username',
            'email',
            'phone',
            'full_name',
            'profile_image_url',
            'role_id',
            'is_active',
            'is_super_admin',
            'last_login',
            'timezone',
            'language',
            'created_at',
            'updated_at'
        ]
