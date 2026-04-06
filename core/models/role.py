from django.db import models
from core.models.tenant import Tenant

class Role(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    slug = models.SlugField()
    permissions = models.JSONField()
    is_system_role = models.BooleanField(default=False)
    description = models.TextField(null=True, blank=True)