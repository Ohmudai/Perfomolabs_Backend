from django.db import models
from core.models.role import Role
from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel


from core.models.user_menu_group import UserMenuGroupModel


class UserMenuSubGroupModel(models.Model):
    
    role = models.ForeignKey(Role,on_delete=models.PROTECT,db_column="role_id", related_name='usb_role')
    group = models.ForeignKey(MenuGroupModel,on_delete=models.PROTECT,db_column="group_id", related_name='usb_menu_group')
    sub_group = models.ForeignKey(MenuSubGroupModel,on_delete=models.PROTECT,db_column="sub_group_id", related_name='usb_menu_group')

    user_group = models.ForeignKey(UserMenuGroupModel,on_delete=models.PROTECT,db_column="user_group_id", related_name='usb_user_menu_group')

    id = models.AutoField(primary_key=True)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "core_user_menu_sub_group"