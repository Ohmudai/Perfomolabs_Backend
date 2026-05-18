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

class AdminUserDetailSerializer(serializers.ModelSerializer):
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

    def validate_email(self, value):
        user_id = self.instance.admin_user_id if self.instance else None
        if AdminUser.objects.exclude(admin_user_id=user_id).filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def validate_username(self, value):
        user_id = self.instance.admin_user_id if self.instance else None
        if AdminUser.objects.exclude(admin_user_id=user_id).filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value
    

class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminUser
        fields =  [
            'admin_user_id',
            'admin_uid',
            'username',
            'email',
            'phone',
            'first_name',
            'last_name',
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

    def validate_email(self, value):
        user_id = self.instance.admin_user_id if self.instance else None
        if AdminUser.objects.exclude(admin_user_id=user_id).filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def validate_username(self, value):
        user_id = self.instance.admin_user_id if self.instance else None
        if AdminUser.objects.exclude(admin_user_id=user_id).filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value