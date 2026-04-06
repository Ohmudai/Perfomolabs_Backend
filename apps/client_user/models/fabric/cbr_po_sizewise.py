from django.db import models


from apps.client_user.models.Common.size import SizeMas


class CbrPoSizewise(models.Model):
    size = models.ForeignKey(SizeMas, db_column='size_id', on_delete=models.PROTECT)

    id = models.AutoField(primary_key=True)
    cbr_id = models.IntegerField()
    po_clrwise_id = models.IntegerField()
    color_id = models.IntegerField()   

    qty = models.IntegerField()
    cut_ord_qty = models.IntegerField()

    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()

    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    class Meta:
        db_table = 'cbr_po_sizewise'
        indexes = [
            models.Index(fields=[ 'po_clrwise_id'], name='po_size_id1')
        ]

    def __str__(self):
        return f"- Color {self.color_id} - Size {self.size_id}"