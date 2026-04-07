from django.db import models
from .bundle_inspection_entry import BundleInspectionEntry
from .defect_mas import MesDefectMas

class BundleInspectionDefect(models.Model):
    inspection = models.ForeignKey(
        BundleInspectionEntry, on_delete=models.CASCADE
    )

    defect = models.ForeignKey(
        MesDefectMas, on_delete=models.CASCADE
    )

    count = models.IntegerField(default=0)

    image = models.ImageField(
        upload_to='defects/', null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "bundle_inspection_defect"

    def __str__(self):
        return f"BundleInspection #{self.id}"