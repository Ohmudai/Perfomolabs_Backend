from rest_framework import serializers
from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel

from django.db import models

class MenuMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuModel
        fields = [
            'id',
            'name',
            'url',
            'unique_id'
        ]


class MenuGroupMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuGroupModel
        fields = [
            'id',
            'name',
            'unique_id'
        ]


class MenuSubGroupMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuSubGroupModel
        fields = [
            'id',
            'name',
            'unique_id'
        ]