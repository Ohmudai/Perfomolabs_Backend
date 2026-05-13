from django.db import models


class ResponsibilityMas(models.Model):
    name             = models.CharField(max_length=60)
    status           = models.BooleanField()
    instant_activity = models.BooleanField(default=False)
    no_instant_tasks = models.IntegerField(default=0)
    created_time     = models.DateTimeField()
    updated_time     = models.DateTimeField()
    created_by       = models.CharField(max_length=191)
    updated_by       = models.CharField(max_length=191)
    tenant           = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "responsibility_mas"
        indexes = [
            models.Index(fields=["id"],     name="idx_responsibility_id"),
            models.Index(fields=["status"], name="idx_responsibility_status"),
        ]

    def __str__(self):
        return self.name