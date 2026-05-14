from django.db import models


class InstantStyleMasModel(models.Model):
    name             = models.CharField(max_length=60)
    status           = models.BooleanField()
    created_time     = models.DateTimeField()
    updated_time     = models.DateTimeField()
    created_by       = models.CharField(max_length=191)
    updated_by       = models.CharField(max_length=191)
    tenant           = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "pl_instant_style_mas"
        indexes = [
            models.Index(fields=["id"],     name="idx_instant_style_id"),
            models.Index(fields=["status"], name="idx_instant_style_status"),
        ]

    def __str__(self):
        return self.name