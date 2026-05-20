from django.db import models
from core.models.user.users import User
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.Common.activity_mas import ActivityMas


class PlInstantTaskDetModel(models.Model):


    plan_st_date = models.DateField(null=True, blank=True)
    plan_end_date = models.DateField(null=True, blank=True)
    step = models.IntegerField(null=True, blank=True)

    instant_mas = models.ForeignKey(PlInstantTaskMasModel, on_delete=models.CASCADE,null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="pl_tk_user")
    eligible_user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="pl_tk_eli_user")
    activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="pl_tk_act")
    src_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="src_activity")
    
    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
    
   
    created_time = models.DateTimeField(auto_now_add=True) 
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)


    class Meta:
        db_table = 'pl_instant_task_det'

    def __str__(self):
        return f"{self.id}"