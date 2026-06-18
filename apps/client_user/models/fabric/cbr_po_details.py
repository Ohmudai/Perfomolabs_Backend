from django.db import models
from apps.client_user.models.fabric.order_entry import CbrEntry  
from apps.client_user.models.Common.sizegroup import SizeGroupMas  

class CbrPoDetails(models.Model):
    id = models.AutoField(primary_key=True)
    po_no = models.CharField(max_length=190)
    po_ex_fac_dt = models.DateField()
    destination = models.CharField(max_length=190,null=True, blank=True)
    total_ord_qty = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    cbr = models.ForeignKey(CbrEntry, on_delete=models.CASCADE,null=True, db_column='cbr_id')
    size_group = models.ForeignKey(SizeGroupMas, on_delete=models.CASCADE,null=True, db_column='size_group_id')

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'cbr_po_details'
        indexes = [
            models.Index(fields=['id'], name='id'),
        ]

        def __str__(self):
            return f"PO {self.id}"

        