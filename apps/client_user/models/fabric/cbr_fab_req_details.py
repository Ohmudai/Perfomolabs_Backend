from django.db import models

class CbrPoFabricReqDetails(models.Model):

    id = models.AutoField(primary_key=True)
    buyer_ord_no = models.CharField(max_length=190)
    style_no = models.CharField(max_length=190)
    part = models.CharField(max_length=190)
    gmt_color = models.CharField(max_length=190)
    fabric_type = models.CharField(max_length=190)    
    fab_uom = models.CharField(max_length=190)
    fabric_color = models.CharField(max_length=190)
    cut_width = models.DecimalField(max_digits=10, decimal_places=2, default=0)   
    uom = models.CharField(max_length=190)
    booking_cons = models.DecimalField(max_digits=10, decimal_places=3, default=0)  
    approved_cons = models.DecimalField(max_digits=10, decimal_places=3, default=0)  
    total_req = models.DecimalField(max_digits=10, decimal_places=3, default=0)  
    excess_perc = models.DecimalField(max_digits=10, decimal_places=3, default=0)  
    excess_req = models.DecimalField(max_digits=10, decimal_places=3, default=0)  
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)

    class Meta:
        db_table = 'cbr_fab_req_details'
              
        def __str__(self):
            return f"PO {self.id}"

        