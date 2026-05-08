from django.db import models

from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails

class CbrPoClrwise(models.Model):
    color = models.ForeignKey(ColorMas, on_delete=models.CASCADE,db_column='color_id')    
    po = models.ForeignKey(CbrPoDetails, on_delete=models.CASCADE,db_column='po_id')

    id = models.AutoField(primary_key=True)
    qty = models.IntegerField()
    cut_ord_qty = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'cbr_po_clrwise'
        indexes = [
            models.Index(fields=['po_id'], name='po_id11'),
        ]