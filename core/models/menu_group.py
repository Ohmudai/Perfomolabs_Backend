from django.db import models
from core.models.tenant import Tenant

class MenuGroupModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    unique_id = models.CharField(max_length=100)   
    s_no = models.IntegerField()
    name = models.CharField(max_length=100)        
    type = models.CharField(max_length=100, default='group')        
    status = models.BooleanField(default=True) 

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "core_menu_group"
        ordering = ['s_no']