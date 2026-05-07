from rest_framework import serializers
from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel


from core.models.user_menu_group import UserMenuGroupModel
from core.models.user_menu_sub_group import UserMenuSubGroupModel
from core.models.user_menu import UserMenuModel

from django.db import models


class MenuSerializer(serializers.ModelSerializer): 

    menu_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuGroupModel.objects.all(),source='menu_group')
    menu_sub_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuSubGroupModel.objects.all(),source='menu_sub_group')

    class Meta:
        model = UserMenuModel
        fields = ['id', 'add_rights', 'edit_rights', 'delete_rights', 'view_rights', 'homepage', 'group_id', 'menu_id', 'role_id', 'sub_group_id']

class MenuSubGroupSerializer(serializers.ModelSerializer): 

    menu_group_id = serializers.PrimaryKeyRelatedField( queryset=MenuGroupModel.objects.all(),source='menu_group')

    class Meta:
        model = UserMenuSubGroupModel
        fields = ['id', 'group_id', 'role_id', 'sub_group_id']



class MenuGroupSaveSerializer(serializers.Serializer):

    role_id = serializers.IntegerField()
    group_list = serializers.ListField()



    def create(self, validated_data):

        role_id = validated_data.get('role_id')
        group_list = validated_data.get('group_list', [])

        
        # DELETE OLD DATA
        UserMenuModel.objects.filter(role_id=role_id).delete()
        UserMenuSubGroupModel.objects.filter(role_id=role_id).delete()
        UserMenuGroupModel.objects.filter(role_id=role_id).delete()

        for group in group_list:

            sub_group_list = group.get('sub_group_list', [])

            if group.get('checked') == True :

                group_obj = UserMenuGroupModel.objects.create(
                    role_id=role_id,
                    group=MenuGroupModel.objects.get(id=group.get('group_id'))
                )

                for sub_group in sub_group_list:
                    
                    if sub_group.get('checked') == True :

                        menu_list = sub_group.get('menu_list', [])

                        sub_group_obj = UserMenuSubGroupModel.objects.create(
                            role_id=role_id,
                            user_group=group_obj,
                            group=MenuGroupModel.objects.get(id=group.get('group_id')),
                            sub_group=MenuSubGroupModel.objects.get(id=sub_group.get('sub_group_id'))
                        )

                        for menu in menu_list:
                            
                           if menu.get('checked') == True :
                                
                                UserMenuModel.objects.create(
                                    role_id=role_id,
                                    user_group=group_obj,
                                    user_sub_group=sub_group_obj,
                                    group=MenuGroupModel.objects.get(id=group.get('group_id')),
                                    sub_group=MenuSubGroupModel.objects.get(id=sub_group.get('sub_group_id')),
                                    menu_id_id=menu.get('menu_id'),
                                    add_rights=menu.get('add_rights', 0),
                                    edit_rights=menu.get('edit_rights', 0),
                                    delete_rights=menu.get('delete_rights', 0),
                                    view_rights=menu.get('view_rights', 0),
                                    homepage=menu.get('homepage', 0)
                                )

        return validated_data
        

