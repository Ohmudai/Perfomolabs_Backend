from django.db import models

from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_issue_mas import MesCuttingFabricIssueMasModel

class MesCuttingFabricIssueDetModel(models.Model):

    roll_id = models.ForeignKey( MesFabricGrnDet, on_delete=models.PROTECT,db_column='roll_id')
    fab_issue_mas_id = models.ForeignKey( MesCuttingFabricIssueMasModel, on_delete=models.PROTECT,db_column='fab_issue_mas_id')   
       
    id = models.AutoField(primary_key=True) 

    roll_no = models.CharField(max_length=50)
    roll_wt = models.DecimalField(max_digits=10, decimal_places=3)   
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_fabric_issue_det"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
