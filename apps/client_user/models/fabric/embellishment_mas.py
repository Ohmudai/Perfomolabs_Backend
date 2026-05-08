from django.db import models
from apps.client_user.models.Common.uom import UomMas


class MesEmbellishmentMas(models.Model):
    """
        embellishment master
    """

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=60)
    uom_id = models.ForeignKey(UomMas, on_delete=models.PROTECT, db_column='uom_id')
    status = models.BooleanField(default=True)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255,null=True, blank=True)
    updated_by = models.CharField(max_length=255,null=True, blank=True)
    session_id = models.CharField(max_length=255,null=True, blank=True)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "embellishment_mas"
        indexes = [
            models.Index(fields=["name", "status"]),
        ]

    def __str__(self):
        return self.name
