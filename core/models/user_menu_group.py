from django.db import models
from core.models.role import Role
from core.models.menu_group import MenuGroupModel


class UserMenuGroupModel(models.Model):
    
    role = models.ForeignKey(Role,on_delete=models.PROTECT,db_column="role_id", related_name='role')
    group = models.ForeignKey(MenuGroupModel,on_delete=models.PROTECT,db_column="group_id", related_name='u_menu_group')

    id = models.AutoField(primary_key=True)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "core_user_menu_group"