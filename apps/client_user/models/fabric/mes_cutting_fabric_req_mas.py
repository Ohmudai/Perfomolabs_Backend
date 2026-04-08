from django.db import models

class MesCuttingFabricReqMasModel(models.Model):

   
    id = models.AutoField(primary_key=True)
    style_id = models.IntegerField(blank=True) 
    plan_id = models.IntegerField(blank=True)  
    gmt_color_id = models.IntegerField(blank=True) 
    fabric_id = models.IntegerField(blank=True) 
    fabric_color_id = models.IntegerField(blank=True)     
    req_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    issue_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    issue_bal_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    utlz_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_fabric_req_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
