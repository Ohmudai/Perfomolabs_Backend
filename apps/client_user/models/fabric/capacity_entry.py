from django.db import models
from apps.client_user.models.Common.company import CompanyMas

class CapacityEntry(models.Model):
    """
    Capacity Entry Model for tracking machine capacity utilization
    """

    id = models.AutoField(primary_key=True)
    month = models.DateField()

 
    cmp = models.ForeignKey(
        CompanyMas,
        on_delete=models.CASCADE,
        null=True, blank=True,
        db_column='cmp_id'   # matches your existing MySQL column
    )

    working_days = models.FloatField()
    per_day_working_hrs = models.IntegerField()
    planned_machine = models.IntegerField(null=True, blank=True)
    installed_machine = models.IntegerField(null=True, blank=True)
    planned_efficiency = models.FloatField(null=True, blank=True)   # fixed spelling
    avg_sam = models.IntegerField(null=True, blank=True)
    avail_mins = models.FloatField(null=True, blank=True)
    avail_mins_plan_effi = models.FloatField(null=True, blank=True)
    booked_mins = models.FloatField(null=True, blank=True)
    planned_pcs = models.IntegerField(null=True, blank=True)
    allotted_pcs = models.IntegerField(null=True, blank=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "tr_capacity_entry"
        indexes = [
            models.Index(fields=["cmp", "month"], name="idx_cmp_month"),
        ]

    def __str__(self):
        return f"Capacity Entry - {self.month} - {self.cmp.name}"