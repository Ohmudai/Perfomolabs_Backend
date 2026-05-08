from django.db import models


class BundleInspectionEntry(models.Model):
    qr_id = models.IntegerField(null=True, blank=True)
   
    remarks = models.CharField(max_length=150)

    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "bundle_inspection_entry"

    def __str__(self):
        return f"BundleInspection #{self.id}"