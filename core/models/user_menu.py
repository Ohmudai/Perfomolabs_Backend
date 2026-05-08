from django.db import models
from core.models.role import Role
from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel

from core.models.user_menu_group import UserMenuGroupModel
from core.models.user_menu_sub_group import UserMenuSubGroupModel


class UserMenuModel(models.Model): 
    
    role = models.ForeignKey(Role,on_delete=models.PROTECT,db_column="role_id", related_name='um_role')
    group = models.ForeignKey(MenuGroupModel,on_delete=models.PROTECT,db_column="group_id", related_name='um_menu_group')
    sub_group = models.ForeignKey(MenuSubGroupModel,on_delete=models.PROTECT,db_column="sub_group_id", related_name='um_menu_sub_group')
    menu_id = models.ForeignKey(MenuModel,on_delete=models.PROTECT,db_column="menu_id", related_name='um_menu')

    
    user_group = models.ForeignKey(UserMenuGroupModel,on_delete=models.PROTECT,db_column="user_group_id", related_name='um_user_menu_group')

    user_sub_group = models.ForeignKey(UserMenuSubGroupModel,on_delete=models.PROTECT,db_column="user_sub_group_id", related_name='um_user_menu_sub_group')

    id = models.AutoField(primary_key=True)
    
    add_rights = models.BooleanField(default=False)
    edit_rights = models.BooleanField(default=False)
    delete_rights = models.BooleanField(default=False)
    view_rights = models.BooleanField(default=False)
    homepage = models.BooleanField(default=False)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "core_user_menu"