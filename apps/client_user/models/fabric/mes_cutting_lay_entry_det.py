from django.db import models

from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_cutting_lay_entry_mas import MesCuttingLayEntryMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_roll_stk import MesCuttingFabricRollStkModel

class MesCuttingLayEntryDetModel(models.Model):

    id = models.AutoField(primary_key=True)

    lay_entry_id = models.ForeignKey(
        MesCuttingLayEntryMasModel,
        on_delete=models.CASCADE,
        db_column='lay_entry_id',
        related_name='rolls'
    )

    roll_id = models.ForeignKey(
        MesCuttingFabricRollStkModel,
        on_delete=models.CASCADE,
        db_column='roll_id',
        related_name='rolls'
    )

    roll_no = models.CharField(max_length=100)
    lot_no = models.CharField(max_length=100)

    shade = models.CharField(max_length=100, null=True, blank=True)

    roll_wt = models.DecimalField(max_digits=10, decimal_places=3)

    no_of_ply = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    used_end_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    unused_end_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    class Meta:
        db_table = "mes_cutting_lay_entry_det"
        indexes = [
            models.Index(fields=["id"]),
            models.Index(fields=["lay_entry_id"]),
        ]

    def __str__(self):
        return str(self.id)