from django.db import models
from core.models.tenant import Tenant

class Department(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    code = models.CharField(max_length=50)

    manager = models.ForeignKey(
        'User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='managed_departments'
    )

    cost_center_code = models.CharField(max_length=50, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)