from django.db import models
from core.models.user.users import User
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.Common.activity_mas import ActivityMas


class PlUserInstantDetModel(models.Model):

    step = models.IntegerField(null=True, blank=True)
    issue_entry_id = models.IntegerField(null=True, blank=True,default=0)
    revised_id = models.IntegerField(null=True, blank=True,default=0)
    qr_id = models.IntegerField(null=True, blank=True)
    completed = models.IntegerField(null=True, blank=True, default=0)
    reject_cnt = models.IntegerField(null=True, blank=True,default=0)
    activity_behavior = models.CharField(null=True, blank=True,max_length=100)
    activity_type = models.CharField(null=True, blank=True,max_length=100)
    plan_st_date = models.DateField(null=True, blank=True)
    plan_end_date = models.DateField(null=True, blank=True)
    act_st_date = models.DateField(null=True, blank=True)
    act_end_date = models.DateField(null=True, blank=True)
    act_deviation = models.IntegerField(null=True, blank=True)
    status = models.CharField(null=True, blank=True,max_length=100)

    instant_mas = models.ForeignKey(PlInstantTaskMasModel, on_delete=models.CASCADE,null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="user_tk_user")
    activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="user_tk_act")
    src_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="user_src_activity")

    eligible_user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="user_tk_eli_user")
    
    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
   
    created_time = models.DateTimeField(auto_now_add=True) 
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)


    class Meta:
        db_table = 'pl_user_instant_det'

    def __str__(self):
        return f"{self.id}"