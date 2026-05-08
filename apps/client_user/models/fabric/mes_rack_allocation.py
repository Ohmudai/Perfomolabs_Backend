from django.db import models
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.models.fabric.mes_rack_mas import MesRackLineDetails


class MesRackAllocation(models.Model):

    rack = models.ForeignKey(
        MesRackLineDetails,
        on_delete=models.CASCADE
    )

    roll = models.ForeignKey(
        MesFabricGrnDet,
        on_delete=models.CASCADE
    )

    allocated_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        db_table = "mes_rack_allocation"
        constraints = [
            models.UniqueConstraint(
                fields=['roll'],
                name='unique_roll_allocation'
            )
        ]

    def __str__(self):
        return f"Rack {self.rack_id} → Roll {self.roll_id}"