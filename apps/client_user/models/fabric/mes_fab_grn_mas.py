from django.db import models


class MesFabricGrnMas(models.Model):
    
    id = models.AutoField(primary_key=True)

    fab_po_id = models.IntegerField(null=True, blank=True)
    lot_no = models.CharField(max_length=100) 
    p_dc_no = models.CharField(max_length=100, null=True) 
    than_no = models.CharField(max_length=100, null=True) 
    grn_no = models.IntegerField(null=True, blank=True) 
    grn_date = models.DateField(null=True, blank=True) 
    no_of_rolls = models.IntegerField(null=True, blank=True) 
    total_qty = models.FloatField(default=0.000)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_fab_grn_mas"
        indexes = [
            models.Index(fields=["fab_po_id"]),
        ]

    def __str__(self):
        return self.fab_po_id
