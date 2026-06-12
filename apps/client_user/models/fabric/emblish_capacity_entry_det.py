from django.db import models
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas


class MesEmblishCapacityEntryDet(models.Model):
    """
        embellishment capacity entry detail
    """

    id = models.AutoField(primary_key=True)
    capacity_entry = models.ForeignKey(
        MesEmblishCapacityEntry,
        on_delete=models.CASCADE,
        db_column='capacity_entry_id'
    )
    emblish_mas = models.ForeignKey(
        MesEmbellishmentMas,
        on_delete=models.CASCADE,
        db_column='emblish_mas_id'
    )
    pd_capacity = models.IntegerField()
    month_capacity = models.BigIntegerField()
    allotted_capacity = models.IntegerField(null=True, blank=True)
    bal_capacity = models.IntegerField(null=True, blank=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "emblish_capacity_entry_det"
        indexes = [
            models.Index(fields=["capacity_entry", "emblish_mas"], name="idx_emblish_capacity_det"),
        ]

    def __str__(self):
        return f"Emblish Capacity Entry Det - {self.capacity_entry.month} - {self.emblish_mas.name}"
