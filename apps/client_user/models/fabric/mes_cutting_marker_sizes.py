from django.db import models

from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet


class MesCuttingMarkerSizes(models.Model):    
    
    marker_det = models.ForeignKey(MesCuttingMarkerDet, on_delete=models.CASCADE,db_column='marker_id', related_name='size_list')

    marker_mas = models.ForeignKey(MesCuttingMarkerMas, on_delete=models.CASCADE,db_column='marker_mas_id')

    id = models.AutoField(primary_key=True)
    size_id = models.IntegerField(blank=False) 
    qty = models.IntegerField(blank=False)    
    cut_plan_qty = models.IntegerField(null=True, blank=True)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_marker_sizes"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return self.id
