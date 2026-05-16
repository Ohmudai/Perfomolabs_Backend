from django.db import models
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas
from apps.client_user.models.planner.pl_template_mas import PlTemplateMas
from apps.client_user.models.fabric.order_entry import CbrEntry  
from core.models.user.users import User    


class PlPlanEntryMas(models.Model):
    cbr                     = models.ForeignKey(CbrEntry, on_delete=models.CASCADE, related_name='plan_entries')
    template                = models.ForeignKey(PlTemplateMas, on_delete=models.CASCADE, related_name='plan_entries')
    ratio                   = models.IntegerField()
    pre_production_duration = models.IntegerField(null=True, blank=True)
    production_duration     = models.IntegerField(null=True, blank=True)
    total_duration          = models.IntegerField(null=True, blank=True)
    plan_st_date            = models.DateField()
    plan_end_date           = models.DateField()
    pre_prod_cmplted        = models.IntegerField(null=True, blank=True)
    created_time            = models.DateTimeField()
    updated_time            = models.DateTimeField()
    created_by              = models.CharField(max_length=255)
    updated_by              = models.CharField(max_length=255)
    tenant                  = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_plan_entry_mas"
        indexes = [
            models.Index(fields=["id"],  name="idx_plan_entry_id"),
            models.Index(fields=["cbr"], name="idx_cbr_id"),
        ]

    def __str__(self):
        return f"PlanEntry {self.id} - CBR {self.cbr_id}"


class PlPlanEntryDet(models.Model):
    plan_mas     = models.ForeignKey(PlPlanEntryMas, on_delete=models.CASCADE, related_name='details')
    activity     = models.ForeignKey(ActivityMas, on_delete=models.CASCADE, related_name='plan_entry_details')
    sequence     = models.IntegerField(null=True, blank=True)
    src_activity = models.ForeignKey(
        ActivityMas,
        on_delete    = models.CASCADE,
        related_name = 'src_plan_entry_details',
        null         = True,
        blank        = True,
    )
    source_delay      = models.IntegerField(null=True, blank=True)
    duration          = models.IntegerField(null=True, blank=True)
    activity_st_date  = models.DateField()
    activity_end_date = models.DateField()
    created_time      = models.DateTimeField()
    updated_time      = models.DateTimeField()
    created_by        = models.CharField(max_length=255)
    updated_by        = models.CharField(max_length=255)
    tenant            = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_plan_entry_det"
        indexes = [
            models.Index(fields=["id"],       name="idx_plan_det_id"),
            models.Index(fields=["plan_mas"], name="idx_plan_mas_id"),
        ]

    def __str__(self):
        return f"PlanDet {self.id} - Plan {self.plan_mas_id}"


class PlPlanResponsibilityDet(models.Model):
    plan_mas     = models.ForeignKey(PlPlanEntryMas, on_delete=models.CASCADE, related_name='responsibilities')
    responsible  = models.ForeignKey(ResponsibilityMas, on_delete=models.CASCADE, related_name='plan_responsibilities')
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='plan_responsibilities')
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by   = models.CharField(max_length=255)
    updated_by   = models.CharField(max_length=255)
    tenant       = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_plan_responsibility_det"

    def __str__(self):
        return f"Responsibility {self.id} - Plan {self.plan_mas_id}"