from django.db import models

from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_ply_det import MesCuttingPlyDetModel
from apps.client_user.models.fabric.mes_cutting_marker_sizes import MesCuttingMarkerSizes
from apps.client_user.models.Common.size import SizeMas


class MesCuttingPlySizesModel(models.Model):    
    
    ply_mas = models.ForeignKey(MesCuttingPlyMasModel, on_delete=models.CASCADE,db_column='ply_mas_id',related_name='size_list')

    ply_det = models.ForeignKey(MesCuttingPlyDetModel, on_delete=models.CASCADE,db_column='ply_det_id')

    marker_size_det = models.ForeignKey(MesCuttingMarkerSizes, on_delete=models.CASCADE,db_column='marker_size_id')
    
    size = models.ForeignKey(SizeMas, on_delete=models.PROTECT,db_column='size_id')

    id = models.AutoField(primary_key=True)
    marker_qty = models.IntegerField(blank=False)    
    cut_plan_qty = models.IntegerField(null=True, blank=True)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_ply_sizes"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return self.id
