from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_user_config import PlUserConfigModel


class UserListSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = "__all__"

class UserConfigSerializer(serializers.ModelSerializer):

    user_name = serializers.CharField(
        source='user.username',
        read_only=True
    )

    reporting_to = serializers.CharField(  allow_null=True,
    required=False,
    source='reporting_to_id' )
    class Meta:
        model = PlUserConfigModel
        fields = ['id', 'res_ids', 'instant_team_ids', 'pl_admin',  'tenant', 'user','user_name','reporting_to','mm','merchant']


    def create(self, validated_data):
        
        config = PlUserConfigModel.objects.create(**validated_data)        
     
        return config
    

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance