from rest_framework import serializers
from core.models.user_menu_group import UserMenuGroupModel
from core.models.user_menu_sub_group import UserMenuSubGroupModel
from core.models.user_menu import UserMenuModel

from core.serializers.menu_mas import MenuMasterSerializer, MenuGroupMasterSerializer, MenuSubGroupMasterSerializer

from django.db import models

class UserMenuSerializer(serializers.ModelSerializer):

    name = serializers.CharField(
        source='menu_id.name',
        read_only=True
    )

    url = serializers.CharField(
        source='menu_id.url',
        read_only=True
    )

    unique_id = serializers.CharField(
        source='menu_id.unique_id',
        read_only=True
    )

    type = serializers.CharField(
        source='menu_id.type',
        read_only=True
    )

    
    icon = serializers.CharField(
        source='menu_id.icon',
        read_only=True
    )
  

    class Meta:
        model = UserMenuModel
        fields = [
            'id',
            'add_rights',
            'edit_rights',
            'delete_rights',
            'view_rights',
            'homepage',
            'name',
            'url',
            'unique_id',
            'type',
            'icon'
        ]


class UserMenuSubGroupSerializer(serializers.ModelSerializer):

    role = serializers.SerializerMethodField()

    name = serializers.CharField(
        source='sub_group.name',
        read_only=True
    )

    unique_id = serializers.CharField(
        source='sub_group.unique_id',
        read_only=True
    )

    type = serializers.CharField(
        source='sub_group.type',
        read_only=True
    )

    icon = serializers.CharField(
        source='sub_group.icon',
        read_only=True
    )

    children = UserMenuSerializer(
        many=True,
        source='um_user_menu_sub_group',
        read_only=True
    )
    
    class Meta:
        model = UserMenuSubGroupModel
        fields = ['id', 'group_id', 'role_id', 'sub_group_id','user_group_id','name','unique_id', 'type','children','role',
            'icon']


    def get_role(self, obj):
        return ['admin', 'Admin']


class UserMenuGroupSerializer(serializers.ModelSerializer):

    name = serializers.CharField(
        source='group.name',
        read_only=True
    )

    unique_id = serializers.CharField(
        source='group.unique_id',
        read_only=True
    )


    type = serializers.CharField(
        source='group.type',
        read_only=True
    )

    children = UserMenuSubGroupSerializer(
        many=True,
        source='usb_user_menu_group',
        read_only=True
    )

    role = serializers.SerializerMethodField()
    isMainParent = serializers.SerializerMethodField()


    class Meta:
        model = UserMenuGroupModel
        fields = [
            'id',
            'role_id',
            'name',
            'unique_id',
            'type',
            'children',
            'role',
            'isMainParent',
        ]


    def get_role(self, obj):
        return ['admin', 'Admin']
    
    def get_isMainParent(self, obj):
        return True