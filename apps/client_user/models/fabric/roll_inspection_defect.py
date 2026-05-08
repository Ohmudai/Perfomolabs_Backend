from django.db import models
from .roll_inspection_entry import RollInspectionEntry
from .defect_mas import MesDefectMas

class RollInspectionDefect(models.Model):
    inspection = models.ForeignKey(
        RollInspectionEntry, on_delete=models.CASCADE
    )

    defect = models.ForeignKey(
        MesDefectMas, on_delete=models.CASCADE
    )

    count = models.IntegerField(default=0)

    image = models.ImageField(
        upload_to='defects/', null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "roll_inspection_defect"

    def __str__(self):
        return f"RollInspection #{self.id}"