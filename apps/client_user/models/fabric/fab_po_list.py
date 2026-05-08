from django.db import models

class FabPoList(models.Model):

    id = models.AutoField(primary_key=True)
    po_no = models.CharField(max_length=100)
    po_date = models.DateField(null=True)
    po_party = models.CharField(max_length=100)
    style_no = models.CharField(max_length=100)
    fab_name = models.CharField(max_length=100)
    fab_type = models.CharField(max_length=100)
    fab_color = models.CharField(max_length=100)
    fab_mill = models.CharField(max_length=100)
    fab_width = models.CharField(max_length=100)
    po_qty = models.DecimalField(max_digits=10, decimal_places=3)
    created_time = models.DateTimeField(null=True, blank=True)
    created_by = models.IntegerField()
    updated_time = models.DateTimeField(auto_now_add=True)
    updated_by = models.IntegerField()
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = 'fab_po_list'

    def __str__(self):
       return f"{self.po_no} - {self.fab_name}"
