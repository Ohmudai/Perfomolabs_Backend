from django.db import models

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel


class MesCuttingIssueLineMasModel(models.Model):

 
    style_id = models.ForeignKey(
        MesStyleMasModel,
        on_delete=models.PROTECT,
        db_column='style_id'
    )  

    gmt_color_id = models.ForeignKey(
        ColorMas,
        on_delete=models.PROTECT,
        db_column='gmt_color_id',
        related_name='issue_gmt_colors'
    )    

    part = models.ForeignKey(
        MesPartMasModel,
        on_delete=models.PROTECT,
        db_column='part_id',
        related_name='issue_parts'
    )

    id = models.AutoField(primary_key=True)

    issue_no = models.CharField(max_length=50, unique=True)
    issue_date = models.DateField(null=True, blank=True)
    total_issue = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    to_location = models.IntegerField(null=True, blank=True)

    to_line = models.IntegerField(null=True, blank=True)

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "mes_cutting_issue_line_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)