from django.db import models
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.models.fabric.mes_rack_mas import MesRackLineDetails
from apps.client_user.models.fabric.mes_cutting_fabric_issue_det import MesCuttingFabricIssueDetModel


class MesRackAllocation(models.Model):

    rack = models.ForeignKey(
        MesRackLineDetails,
        on_delete=models.CASCADE
    )

    roll = models.ForeignKey(
        MesFabricGrnDet,
        on_delete=models.CASCADE
    )

    fab_issue_id = models.IntegerField(null=True, blank=True) 

    allocated_at = models.DateTimeField(
        auto_now_add=True
    )

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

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