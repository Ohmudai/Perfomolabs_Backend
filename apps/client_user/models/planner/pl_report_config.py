from django.db import models


class PlReportConfigModel(models.Model):

    id = models.AutoField(primary_key=True)

    report_id = models.CharField(max_length=150,blank=True)

    key_activity_config = models.CharField(max_length=150, blank=True)  
    
    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)  

    class Meta:
        db_table = "pl_report_config"
        indexes = [
            models.Index(fields=["tenant"]),
        ]

    def __str__(self):
        return str(self.tenant)
