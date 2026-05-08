from django.db import models

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet

class MesCuttingFabricRollStkModel(models.Model):


    style_id = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    plan_id = models.ForeignKey( MesPriorityPlanMasModel, on_delete=models.PROTECT,db_column='plan_id') 
    gmt_color_id = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id', related_name='stk_gmt_color')
    fabric_id = models.ForeignKey( MesFabricMasModel, on_delete=models.PROTECT,db_column='fabric_id')    
    fabric_color_id = models.ForeignKey( ColorMas, on_delete=models.PROTECT,db_column='fabric_color_id',related_name='stk_fab_color')
    part = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='stk_part')
    roll_id = models.ForeignKey( MesFabricGrnDet, on_delete=models.PROTECT,db_column='roll_id')
    
    id = models.AutoField(primary_key=True)
  

    roll_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    lot_no = models.CharField(blank=False,default='',max_length=100)   
    shade = models.CharField(blank=False,default='',max_length=100)   
    roll_no = models.CharField(blank=False,default='',max_length=100) 
    utlized_id = models.DecimalField(max_digits=10, decimal_places=0, default=0)    
    planned_plys = models.DecimalField(max_digits=10, decimal_places=0, default=0)    
    cutted_plys = models.DecimalField(max_digits=10, decimal_places=0, default=0)    
    used_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)    
    unused_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)                     
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_cutting_fabric_roll_stk"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
