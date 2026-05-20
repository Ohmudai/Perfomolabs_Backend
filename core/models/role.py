from django.db import models
from core.models.tenant import Tenant
from core.models.company import Company

class Role(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=1)
    
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=100)
    slug = models.SlugField()
    permissions = models.JSONField()
    is_system_role = models.BooleanField(default=False)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
 
    class Meta:
        db_table = "core_role"
        managed = True