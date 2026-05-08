from django.db import models

from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet


class MesCuttingPlyDetModel(models.Model):    
    
    ply_mas = models.ForeignKey(MesCuttingPlyMasModel, on_delete=models.CASCADE,db_column='ply_mas_id', related_name='marker_list')

    marker_id = models.ForeignKey(MesCuttingMarkerDet, on_delete=models.PROTECT,db_column='marker_id')

    id = models.AutoField(primary_key=True)

    ley_length = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)       
    total_plies = models.IntegerField(blank=False) 
    total_fab_required = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)  
    cut_plan_qty = models.IntegerField(blank=False)   
    pli_perc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  
    ley_length_shrink = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)  
    ley_width_shrink = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)  
    eff = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_ply_det"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return f"PlyDet {self.id}"