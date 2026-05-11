from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_user_config import PlUserConfigModel


class UserListSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = "__all__"

class UserConfigSerializer(serializers.ModelSerializer):

    class Meta:
        model = PlUserConfigModel
        fields = "__all__"
