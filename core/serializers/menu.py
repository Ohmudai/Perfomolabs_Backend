from rest_framework import serializers
from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel

from django.db import models

class MenuGroupSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuGroupModel
        fields = ['id', 's_no', 'name', 'status', 'unique_id']
        
        
class MenuSubGroupSerializer(serializers.ModelSerializer): 

    menu_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuGroupModel.objects.all(),source='menu_group')

    class Meta:
        model = MenuSubGroupModel
        fields = ['id', 's_no', 'name', 'status','menu_group_id','unique_id','icon']


class MenuSerializer(serializers.ModelSerializer): 

    menu_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuGroupModel.objects.all(),source='menu_group')
    menu_sub_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuSubGroupModel.objects.all(),source='menu_sub_group')

    class Meta:
        model = MenuModel
        fields = ['id', 'unique_id', 's_no', 'name', 'url', 'status',  'menu_group_id', 'menu_sub_group_id','icon']