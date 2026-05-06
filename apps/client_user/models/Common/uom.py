from django.db import models
from core.models.tenant import Tenant
from core.models.company import Company
class UomMas(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=191)
    decimal = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'uom_mas'
        indexes = [
            models.Index(fields=['is_active'], name='idx_uom_status'),
        ]

    def __str__(self):
        return self.name