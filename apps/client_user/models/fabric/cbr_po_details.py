from django.db import models

class CbrPoDetails(models.Model):
    id = models.AutoField(primary_key=True)
    buyer_ord_no = models.CharField(max_length=255)
    buyer_ord_dt = models.DateField()    
    buyer_ex_fac_dt = models.DateField()
    po_no = models.CharField(max_length=255)
    po_ex_fac_dt = models.DateField()
    buyer_name = models.CharField(max_length=255)
    buyer_id = models.IntegerField()
    style_no = models.CharField(max_length=255)
    style_id = models.IntegerField()
    style_type = models.CharField(max_length=255)
    total_ord_qty = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = 'cbr_po_details'
        indexes = [
            models.Index(fields=['id'], name='id'),
        ]

        def __str__(self):
            return f"PO {self.id}"

        