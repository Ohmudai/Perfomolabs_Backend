from django.db import models

class CbrEntry(models.Model):
    id = models.AutoField(primary_key=True)
    cbr_no = models.IntegerField()
    allocate_type = models.CharField(max_length=255)
    type = models.CharField(max_length=255)
    party_id = models.IntegerField()
    po_type = models.CharField(max_length=255)
    cmp_id = models.IntegerField()
    mm_id = models.IntegerField()
    merchant_id = models.IntegerField()
    ord_rec_date = models.DateField()
    order_entry_date = models.DateField(null=True, blank=True)
    pattern_ref_no = models.CharField(max_length=255)
    shipment_via = models.CharField(max_length=255)
    buyer_id = models.IntegerField()
    buyer_dept_id = models.IntegerField()
    month = models.DateField(null=True, blank=True)
    style_id = models.IntegerField()
    style_type_id = models.IntegerField()
    sustain_fab_id = models.IntegerField()
    desc = models.CharField(max_length=255)
    ex_factory_date = models.DateField()
    gray_fabric = models.CharField(max_length=255)
    buyer_style_no = models.CharField(max_length=255)
    gray_fabric_type_id = models.IntegerField()
    approx_sam = models.DecimalField(max_digits=10, decimal_places=2)
    season_id = models.IntegerField()
    fabric_type_id = models.CharField(max_length=255)
    emplishment_id = models.CharField(max_length=255)
    no_of_stitch = models.IntegerField()
    pack_mas_id = models.IntegerField()
    currency_id = models.IntegerField()
    booking_acc_id = models.IntegerField()
    order_qty = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=3)
    order_value = models.DecimalField(max_digits=10, decimal_places=3)
    po_qty = models.IntegerField()
    remarks = models.CharField(max_length=255)
    plan_id = models.IntegerField()
    cbr_img_url = models.TextField(null=True, blank=True)
    completed = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = 'cbr_entry'
        indexes = [
            models.Index(fields=['id'], name='idx_cbr_entry_id'),
            models.Index(fields=['plan_id', 'cmp_id'], name='idx_planid_cmpid'),
            models.Index(fields=['cmp_id'], name='idx_cmpid'),
            models.Index(fields=['type'], name='idx_type'),
            models.Index(fields=['cbr_no'], name='idx_cbr_no'),
            models.Index(fields=['buyer_id'], name='idx_buyer_id'),
            models.Index(fields=['style_id'], name='idx_style_id'),
            models.Index(fields=['buyer_style_no'], name='idx_buyer_style_no'),
        ]

        def __str__(self):
            return f"PO {self.id}"

        