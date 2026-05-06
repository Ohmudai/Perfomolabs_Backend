from django.db import models
from core.models.tenant import Tenant
from core.models.company import Company
class HsnMas(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=60)
    hsn_code = models.CharField(max_length=191)

    igst_perc = models.DecimalField(max_digits=10, decimal_places=2)
    cgst_perc = models.DecimalField(max_digits=10, decimal_places=2)
    sgst_perc = models.DecimalField(max_digits=10, decimal_places=2)

    status = models.BooleanField(default=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    session_id = models.CharField(max_length=191)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'hsn_mas'
        indexes = [
            models.Index(fields=['status'], name='idx_hsn_status'),
        ]

    def __str__(self):
        return f"{self.name} ({self.hsn_code})"