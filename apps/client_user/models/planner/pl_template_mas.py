from django.db import models
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.Common.activity_mas import ActivityMas


class PlTemplateMas(models.Model):
    name                    = models.CharField(max_length=60)
    buyer                   = models.ForeignKey(BuyerMas, on_delete=models.CASCADE, blank=True,null=True)
    pre_production_duration = models.IntegerField(null=True, blank=True)
    production_duration     = models.IntegerField(null=True, blank=True)
    status                  = models.BooleanField()
    created_time            = models.DateTimeField()
    updated_time            = models.DateTimeField()
    created_by              = models.CharField(max_length=255)
    updated_by              = models.CharField(max_length=255)
    tenant                  = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_template_mas"
        indexes = [
            models.Index(fields=["id"],     name="idx_pl_template_mas_id"),
            models.Index(fields=["status"], name="idx_pl_template_mas_status"),
        ]

    def __str__(self):
        return self.name


class PlTemplateActivity(models.Model):
    template_mas  = models.ForeignKey(PlTemplateMas, on_delete=models.CASCADE, related_name='activities',db_column='template_mas_id')
    activity      = models.ForeignKey(ActivityMas, on_delete=models.CASCADE, related_name='template_activities',db_column='activity_id')
    duration      = models.IntegerField(null=True, blank=True)
    no_of_pcs     = models.IntegerField(null=True, blank=True)

    # NULL = OrderSheet (-1 in frontend), valid FK = actual activity
    src_activity  = models.ForeignKey(
        ActivityMas,
        on_delete    = models.SET_NULL,
        related_name = 'src_template_activities',
        null         = True,
        blank        = True,
        db_column='src_activity_id',
    )

    sub_srcs      = models.CharField(max_length=255, null=True, blank=True)
    source_delay  = models.IntegerField(null=True, blank=True)
    sequence      = models.IntegerField()
    session_id    = models.CharField(max_length=255, null=True, blank=True)
    created_time  = models.DateTimeField()
    updated_time  = models.DateTimeField()
    created_by    = models.CharField(max_length=255)
    updated_by    = models.CharField(max_length=255)
    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_template_activity"
        indexes = [
            models.Index(fields=["id"],           name="idx_pl_template_activity_id"),
            models.Index(fields=["template_mas"], name="idx_pl_template_act_mas_id"),
            models.Index(fields=["activity"],     name="idx_pl_template_activity_id2"),
        ]

    def __str__(self):
        return f"{self.template_mas.name} - {self.activity_id}"