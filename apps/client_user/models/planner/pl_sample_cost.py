from django.db import models
from core.models.user.users import User
from apps.client_user.models.fabric.order_entry import CbrEntry


class PlSamplePcCostEntry(models.Model):
    date            = models.DateField()
    type            = models.CharField(max_length=255)
    tailor_id       = models.IntegerField(null= True,blank= True)
    style_no        = models.CharField(max_length=255)
    rate            = models.FloatField(null= True,blank= True)
    qty             = models.IntegerField(null= True,blank= True)
    amount          = models.FloatField(null= True,blank= True)
    man_power       = models.IntegerField(null= True,blank= True)
    man_power_cost  = models.FloatField(null= True,blank= True)
    created_time    = models.DateTimeField(null= True,blank= True)
    updated_time    = models.DateTimeField(null= True,blank= True)
    created_by      = models.CharField(max_length=255,null= True,blank= True)
    updated_by      = models.CharField(max_length=255,null= True,blank= True)
    session_id      = models.CharField(max_length=255,null= True,blank= True)
    tenant          = models.ForeignKey(
        'core.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    class Meta:
        db_table = "pl_sample_pc_cost_entry"
        indexes = [
            models.Index(fields=["id"], name="idx_sample_pc_cost_id"),
            models.Index(fields=["date"], name="idate"),
        ]

    def __str__(self):
        return f"SamplePcCostEntry {self.id}"
        

