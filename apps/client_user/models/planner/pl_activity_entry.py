from django.db import models
from apps.client_user.models.fabric.order_entry import CbrEntry  
from apps.client_user.models.Common.activity_mas import ActivityMas   # assuming activity master table
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet   # assuming activity master table

class PlActivityEntry(models.Model):
    completed_date   = models.DateField()
    
    # Foreign key to cbr_entry
    cbr             = models.ForeignKey(
        CbrEntry,
        on_delete=models.CASCADE,
        related_name='activity_entries'
    )

    # Foreign key to activity master
    activity        = models.ForeignKey(
        ActivityMas,
        on_delete=models.CASCADE,
        related_name='activity_entries'
    )

    trans        = models.ForeignKey(
        PlanUserDet,
        on_delete=models.CASCADE,
        related_name='activity_list'
    )

    status          = models.CharField(max_length=255)
    file            = models.CharField(max_length=255)
    remarks         = models.CharField(max_length=255)

    created_time    = models.DateTimeField()
    updated_time    = models.DateTimeField()

    created_by      = models.CharField(max_length=255)
    updated_by      = models.CharField(max_length=255)

    
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True) 

    class Meta:
        db_table = "pl_activity_entry"
        indexes = [
            models.Index(fields=["id"], name="idx_activity_entry_id"),
            models.Index(fields=["cbr"], name="idx_activity_cbr_id"),
            models.Index(fields=["activity"], name="idx_act_activity_id"),
        ]

    def __str__(self):
        return f"ActivityEntry {self.id} - CBR {self.cbr_id}"