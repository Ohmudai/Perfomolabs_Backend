from django.db import models

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel

class MesPriorityPlanMasModel(models.Model):
    
    style_id = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    
    id = models.AutoField(primary_key=True)
    plan_no = models.CharField(max_length=190,blank=True) 
    po_ids = models.CharField(max_length=190,blank=True) 
    process_ids = models.CharField(max_length=190,blank=True) 
    total_po_qty = models.IntegerField(null=True, blank=True) 
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_priority_plan_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
