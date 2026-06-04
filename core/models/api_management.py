from django.db import models
from core.models.tenant import Tenant

class ConnectionAuthModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    s_no = models.IntegerField()
    company_id = models.IntegerField(null=True, blank=True)
    name = models.CharField(max_length=100)        
    auth_type = models.CharField(max_length=100)     
    key = models.TextField(null=True, blank=True)     
    value = models.TextField(null=True, blank=True)     
    add_to = models.CharField(max_length=100, null=True, blank=True)
    bearer_token = models.TextField(null=True, blank=True)
    add_to_jwt = models.CharField(max_length=100, null=True, blank=True)
    algorithm = models.CharField(max_length=500, null=True, blank=True)
    secret = models.CharField(max_length=100, null=True, blank=True)
    username = models.CharField(max_length=100, null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True)
    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = "core_company_api_auth_dtl"
        ordering = ['s_no']

        constraints = [
        models.UniqueConstraint(
            fields=['company_id', 'name', 'auth_type'],
            name='unique_company_auth'
        )
    ]