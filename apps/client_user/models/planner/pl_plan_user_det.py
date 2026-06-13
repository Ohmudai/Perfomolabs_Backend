from django.db import models
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.models.fabric.order_entry import CbrEntry       
from apps.client_user.models.Common.color import ColorMas        
from core.models.user.users import User               


class PlanUserDet(models.Model):
    plan_mas             = models.ForeignKey(PlPlanEntryMas, on_delete=models.CASCADE, related_name='user_details')
    cbr                  = models.ForeignKey(CbrEntry,       on_delete=models.CASCADE, related_name='plan_user_details')
    user                 = models.ForeignKey(User,          on_delete=models.CASCADE, related_name='plan_user_details')
    eligible_user        = models.ForeignKey(User,          on_delete=models.CASCADE, related_name='plan_eligible_user_details')
    activity             = models.ForeignKey(ActivityMas,    on_delete=models.CASCADE, related_name='plan_user_details')    
    sequence     = models.IntegerField(null=True, blank=True)
    src_activity         = models.ForeignKey(
        ActivityMas,
        on_delete    = models.SET_NULL,
        related_name = 'src_plan_user_details',
        null         = True,
        blank        = True,
    )
    color                = models.ForeignKey(ColorMas,       on_delete=models.SET_NULL, related_name='plan_user_details', null=True, blank=True)
    activity_behavior    = models.CharField(max_length=255,  null=True, blank=True)
    activity_type        = models.CharField(max_length=255,  null=True, blank=True)
    plan_st_date         = models.DateField()
    plan_end_date        = models.DateField()
    revise_plan_st_date  = models.DateField(null=True, blank=True)
    revise_plan_end_date = models.DateField(null=True, blank=True)
    act_st_date          = models.DateField(null=True, blank=True)
    act_end_date         = models.DateField(null=True, blank=True)
    act_deviation        = models.IntegerField(null=True, blank=True)
    total_deviation      = models.IntegerField(null=True, blank=True)
    order_deviation      = models.IntegerField(null=True, blank=True)
    completed = models.IntegerField(default=0, blank=True)
    reject_cnt           = models.IntegerField(null=True, blank=True)
    issue_entry_id       = models.IntegerField(null=True, blank=True)
    qty                  = models.IntegerField(null=True, blank=True)
    status               = models.CharField(max_length=255,  null=True, blank=True)
    order_status         = models.CharField(max_length=255,  null=True, blank=True)
    created_time         = models.DateTimeField()
    updated_time         = models.DateTimeField()
    created_by           = models.CharField(max_length=255)
    updated_by           = models.CharField(max_length=255)
    tenant               = models.ForeignKey('core.Tenant',  on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_plan_user_det"
        indexes = [
            models.Index(fields=["id"],       name="idx_plan_user_det_id"),
            models.Index(fields=["plan_mas"], name="idx_plan_user_det_mas_id"),
            models.Index(fields=["cbr"],      name="idx_plan_user_det_cbr_id"),
            models.Index(fields=["activity"], name="idx_plan_user_det_activity_id"),
        ]

    def __str__(self):
        return f"PlanUserDet {self.id} - Plan {self.plan_mas_id}"