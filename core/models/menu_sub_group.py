from django.db import models
from core.models.menu_group import MenuGroupModel


class MenuSubGroupModel(models.Model):
    
    menu_group = models.ForeignKey(MenuGroupModel,on_delete=models.PROTECT,db_column="menu_group_id", related_name='menu_group')


    id = models.AutoField(primary_key=True)
    unique_id = models.CharField(max_length=100)    
    s_no = models.IntegerField()
    name = models.CharField(max_length=100)        
    status = models.BooleanField(default=True)    
    icon = models.CharField(max_length=100)     

    type = models.CharField(max_length=100, default='collapse')       

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "core_menu_sub_group"
        ordering = ['s_no']