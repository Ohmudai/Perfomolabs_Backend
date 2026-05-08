from django.db import models

class SizeGroupMas(models.Model):    
    name         = models.CharField(max_length=191)
    sizes        = models.CharField(max_length=191, blank=True, default='')  # added blank=True
    status       = models.BooleanField(default=True)
    created_time = models.DateTimeField(null=True, blank=True)
    updated_time = models.DateTimeField(null=True, blank=True)
    created_by   = models.CharField(max_length=191, blank=True, default='')
    updated_by   = models.CharField(max_length=191, blank=True, default='')
    tenant       = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "size_group_mas"
        indexes  = [
            models.Index(fields=["id"],     name="idx_sizegroup_id"),
            models.Index(fields=["status"], name="idx_sizegroup_status"),
        ]

    def __str__(self):
        return self.name