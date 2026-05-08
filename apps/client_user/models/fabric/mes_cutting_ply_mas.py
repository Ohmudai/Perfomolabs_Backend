from django.db import models

from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.part import MesPartMasModel

class MesCuttingPlyMasModel(models.Model):

    plan = models.ForeignKey(MesPriorityPlanMasModel, on_delete=models.PROTECT,db_column='plan_id')
    gmt_color = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id', related_name='gmt_color')
    fabric = models.ForeignKey(MesFabricMasModel, on_delete=models.PROTECT,db_column='fabric_id')
    fabric_color = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='fab_color_id',related_name='fab_color')
    
    style_id = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    
    part = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='pl_part')

   
    id = models.AutoField(primary_key=True)
    avg_cons = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)   
    per_pcs_ply = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)   
    total_plies = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)   
    fab_req_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)  
    cut_plan_qty = models.IntegerField(blank=False)        
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_cutting_ply_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
