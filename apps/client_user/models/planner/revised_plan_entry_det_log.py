from django.db import models
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas


class RevisedPlanEntryDetLog(models.Model):
    plan_mas     = models.ForeignKey(PlPlanEntryMas, on_delete=models.CASCADE, db_column='plan_mas_id', related_name='revised_logs')
    activity     = models.ForeignKey(ActivityMas, on_delete=models.CASCADE, db_column='activity_id', related_name='revised_logs')
    sequence     = models.IntegerField()
    src_activity = models.ForeignKey(
        ActivityMas,
        on_delete=models.SET_NULL,
        db_column='src_activity',
        related_name='src_revised_logs',
        null=True,
        blank=True
    )
    source_delay      = models.IntegerField(default=0)
    duration          = models.IntegerField(default=0)
    activity_st_date  = models.DateField(null=True, blank=True)
    activity_end_date = models.DateField(null=True, blank=True)
    created_time      = models.DateTimeField()
    updated_time      = models.DateTimeField()
    created_by        = models.CharField(max_length=255)
    updated_by        = models.CharField(max_length=255)
    session_id        = models.CharField(max_length=255, blank=True)

    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "revised_plan_entry_det_log"
        indexes = [
            models.Index(fields=["id"],       name="idx_revised_det_id"),
            models.Index(fields=["plan_mas"], name="idx_revised_mas_id"),
            models.Index(fields=["tenant"],   name="idx_revised_tenant_id"),
        ]

    def __str__(self):
        return f"RevisedLog {self.id} - Plan {self.plan_mas_id}"