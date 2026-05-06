from django.db import models

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel

# NEW IMPORTS (as you asked)
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_layers import MesCuttingLotPlanMarkerLayers
from apps.client_user.models.fabric.part import MesPartMasModel


class MesCuttingLayEntryMasModel(models.Model):

    id = models.AutoField(primary_key=True)

    date = models.DateField()
    time = models.TimeField(null=True, blank=True)

    style_id = models.ForeignKey(
        MesStyleMasModel,
        on_delete=models.PROTECT,
        db_column='style_id'
    )

    lot_plan_id = models.ForeignKey(
        MesCuttingLotPlanMas,
        on_delete=models.PROTECT,
        db_column='lot_plan_id'
    )

    lot_plan_lay_id = models.ForeignKey(
        MesCuttingLotPlanMarkerLayers,
        on_delete=models.PROTECT,
        db_column='lot_plan_lay_id'
    )

    plan_id = models.ForeignKey(
        MesPriorityPlanMasModel,
        on_delete=models.PROTECT,
        db_column='plan_id'
    )

    fabric_id = models.ForeignKey(
        MesFabricMasModel,
        on_delete=models.PROTECT,
        db_column='fabric_id'
    )

    fabric_color_id = models.ForeignKey(
        ColorMas,
        on_delete=models.PROTECT,
        db_column='fabric_color_id',
        related_name='lay_entry_fabric_colors'
    )

    gmt_color_id = models.ForeignKey(
        ColorMas,
        on_delete=models.PROTECT,
        db_column='gmt_color_id',
        related_name='lay_entry_gmt_colors'
    )

    part_id = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='lay_entry_part')

    planned_plies = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    total_issue = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    total_no_of_ply = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    total_used_bit = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    total_unused_bit = models.DecimalField(max_digits=12, decimal_places=3, default=0)

    piece_per_bundle = models.IntegerField(null=True, blank=True)
    bundling_completed = models.BooleanField(blank=False,default=False)

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "mes_cutting_lay_entry_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)