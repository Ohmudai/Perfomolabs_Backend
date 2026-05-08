from django.db import models

from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel
from apps.client_user.models.Common.size import SizeMas

class MesCutBundlePieceStkModel(models.Model):

    style_id = models.ForeignKey(MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    plan_id = models.ForeignKey(MesPriorityPlanMasModel, on_delete=models.PROTECT,db_column='plan_id')
    gmt_color_id = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id',related_name='pc_stk_gmt_color')
    fabric_id = models.ForeignKey(MesFabricMasModel, on_delete=models.PROTECT,db_column='fabric_id')
    fabric_color_id = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='fabric_color_id', related_name='pc_stk_fab_color')    
    part = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='pc_stk_part')

    bundle = models.ForeignKey(MesCutBundleStkModel, on_delete=models.PROTECT,db_column='budle_stk_id',related_name='pc_stk_bundle')

    size = models.ForeignKey(SizeMas, on_delete=models.PROTECT,db_column='size_id',related_name='pc_stk_size')

    id = models.AutoField(primary_key=True)  
    location_id = models.IntegerField(blank=False,default=0)
    lay_id = models.IntegerField(blank=False,default=0)
    barcode_id = models.IntegerField(blank=False,default=0)
    piece_no = models.IntegerField(blank=False,default=0)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'mes_cut_bundle_piece_stk'
              
        def __str__(self):
            return f"LP {self.id}"

        