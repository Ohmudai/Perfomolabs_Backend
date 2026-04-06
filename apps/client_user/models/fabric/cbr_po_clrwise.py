from django.db import models

from apps.client_user.models.Common.color import ColorMas

class CbrPoClrwise(models.Model):
    color = models.ForeignKey(ColorMas, on_delete=models.CASCADE,db_column='color_id')

    id = models.AutoField(primary_key=True)
    cbr_id = models.IntegerField()
    qty = models.IntegerField()
    cut_ord_qty = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    class Meta:
        db_table = 'cbr_po_clrwise'
        indexes = [
            models.Index(fields=['cbr_id'], name='po_id5'),
        ]