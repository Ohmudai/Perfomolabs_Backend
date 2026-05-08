from django.db import models

from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas


class MesFabricGrnDet(models.Model):
      

    id = models.AutoField(primary_key=True)

    grn = models.ForeignKey( MesFabricGrnMas, on_delete=models.CASCADE,db_column='fab_grn_id', related_name='roll_list')
  
    fab_po_id = models.IntegerField(null=True, blank=True)
    than_no = models.CharField(max_length=100) 
    roll_no = models.IntegerField() 
    roll_wt = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_fab_grn_det"
        indexes = [
            models.Index(fields=["fab_po_id"]),
        ]

    def __str__(self):
        return self.fab_po_id
