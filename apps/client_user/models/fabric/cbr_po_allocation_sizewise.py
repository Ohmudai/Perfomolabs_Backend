from django.db import models


from apps.client_user.models.Common.size import SizeMas


class CbrPoAllocationSizewise(models.Model):
    size = models.ForeignKey(SizeMas, db_column='size_id', on_delete=models.CASCADE)

    id = models.AutoField(primary_key=True)
    po_id = models.IntegerField()
    po_clrwise_id = models.IntegerField()
    color_id = models.IntegerField()   

    qty = models.FloatField()

    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()

    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'cbr_po_allocation_sizewise'
        indexes = [
            models.Index(fields=['po_id', 'po_clrwise_id'], name='po_id1')
        ]

    def __str__(self):
        return f"PO {self.po_id} - Color {self.color_id} - Size {self.size_id}"