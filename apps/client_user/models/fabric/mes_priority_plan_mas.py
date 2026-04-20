from django.db import models


class MesPriorityPlanMasModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    style_id = models.IntegerField(null=True, blank=True) 
    plan_no = models.CharField(max_length=190,blank=True) 
    po_ids = models.CharField(max_length=190,blank=True) 
    total_po_qty = models.IntegerField(null=True, blank=True) 
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_priority_plan_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
