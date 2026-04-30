from django.db import models

from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas
from apps.client_user.models.fabric.mes_cutting_lot_plan_markers import MesCuttingLotPlanMarkers

class MesCuttingLotPlanMarkerLayers(models.Model):

    lot_plan_mas_id = models.ForeignKey(MesCuttingLotPlanMas, on_delete=models.CASCADE,db_column='lot_plan_mas_id')    
    lot_plan_marker_id = models.ForeignKey(MesCuttingLotPlanMarkers, on_delete=models.PROTECT,db_column='lot_plan_marker_id')


    id = models.AutoField(primary_key=True)
    lay_no = models.IntegerField(blank=False,default=0)
    planned_plies = models.IntegerField(blank=False,default=0)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    class Meta:
        db_table = 'mes_cutting_lot_plan_marker_layers'
              
        def __str__(self):
            return f"lPS {self.id}"

        