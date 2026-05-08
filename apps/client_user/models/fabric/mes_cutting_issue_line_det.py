from django.db import models

from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cutting_issue_line_mas import MesCuttingIssueLineMasModel

class MesCuttingIssueLineDetModel(models.Model):

    bundle_stk_id = models.ForeignKey( MesCutBundleStkModel, on_delete=models.PROTECT,db_column='bundle_stk_id')
    line_issue_mas_id = models.ForeignKey( MesCuttingIssueLineMasModel, on_delete=models.PROTECT,db_column='line_issue_mas_id')   
       
    id = models.AutoField(primary_key=True) 

    bundle_no = models.CharField(max_length=50)
    piece_count = models.DecimalField(max_digits=10, decimal_places=3)   
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_issue_line_det"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
