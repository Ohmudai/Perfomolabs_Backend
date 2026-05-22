from django.db import models
from apps.client_user.models.Common.activity_mas import ActivityMas


class PlInstantTemplateMas(models.Model):
    name                    = models.CharField(max_length=60)
    status                  = models.BooleanField()
    created_time            = models.DateTimeField()
    updated_time            = models.DateTimeField()
    created_by              = models.CharField(max_length=255)
    updated_by              = models.CharField(max_length=255)
    tenant                  = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_instant_template_mas"
        indexes = [
            models.Index(fields=["id"],     name="idx_pl_istemplate_mas_id"),
            models.Index(fields=["status"], name="idx_pl_istemplate_mas_status"),
        ]

    def __str__(self):
        return self.name


class PlInstantTemplateActivity(models.Model):
    template_mas  = models.ForeignKey(PlInstantTemplateMas, on_delete=models.CASCADE, related_name='is_activities')
    activity      = models.ForeignKey(ActivityMas, on_delete=models.CASCADE, related_name='is_template_activities')
  
    duration  = models.IntegerField(null=True, blank=True)
    sequence      = models.IntegerField()
    created_time  = models.DateTimeField()
    updated_time  = models.DateTimeField()
    created_by    = models.CharField(max_length=255)
    updated_by    = models.CharField(max_length=255)
    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_instant_template_activity"
        indexes = [
            models.Index(fields=["id"],           name="idx_pl_istemplate_activity_id"),
            models.Index(fields=["template_mas"], name="idx_pl_istemplate_act_mas_id"),
            models.Index(fields=["activity"],     name="idx_pl_istemplate_activity_id2"),
        ]

    def __str__(self):
        return f"{self.template_mas.name} - {self.activity_id}"