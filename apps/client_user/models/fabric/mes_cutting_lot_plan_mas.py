from django.db import models

from apps.client_user.models.fabric.fabric_type import MesFabricTypeMas
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_issue_mas import MesCuttingFabricIssueMasModel

class MesCuttingLotPlanMas(models.Model):

    style_id = models.ForeignKey(MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    plan_id = models.ForeignKey(MesPriorityPlanMasModel, on_delete=models.PROTECT,db_column='plan_id')
    gmt_color_id = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id',related_name='lp_gmt_color')
    fabric_id = models.ForeignKey(MesFabricTypeMas, on_delete=models.PROTECT,db_column='fabric_id')
    fabric_color_id = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='fabric_color_id', related_name='lp_fab_color')    
    part = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='lp_part')
    fab_issue = models.ForeignKey(MesCuttingFabricIssueMasModel, on_delete=models.PROTECT,db_column='issue_id',related_name='lp_issue')

    id = models.AutoField(primary_key=True)
    plan_date = models.DateField()
    po_ids = models.CharField(max_length=150)
    fab_plan_qty = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)  
    can_cut_qty = models.IntegerField(blank=False,default=0)
    lot_plan_no = models.IntegerField(blank=False,default=0)
    req_total_plies = models.IntegerField(blank=False,default=0)
    max_plies = models.IntegerField(blank=False,default=0)
    plies_cnt_perc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'mes_cutting_lot_plan_mas'
              
        def __str__(self):
            return f"LP {self.id}"

        