from django.db import models

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_type import MesFabricTypeMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.Common.uom import UomMas

class CbrPoFabricReqDetails(models.Model):

    
    style = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    part = models.ForeignKey( MesPartMasModel, on_delete=models.PROTECT,db_column='part_id')
    gmt_color = models.ForeignKey( ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id',related_name="ord_gmt_color")
    fab_type = models.ForeignKey( MesFabricTypeMas, on_delete=models.PROTECT,db_column='fab_type_id')
    fab = models.ForeignKey( MesFabricMasModel, on_delete=models.PROTECT,db_column='fab_id')
    fab_uom = models.ForeignKey( ColorMas, on_delete=models.PROTECT,db_column='fab_uom_id')
    fab_color = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='fab_color_id',related_name="ord_fab_color")
    width_uom = models.ForeignKey( UomMas, on_delete=models.PROTECT,db_column='w_uom_id')

    id = models.AutoField(primary_key=True)
    buyer_ord_no = models.CharField(max_length=190)
    style_no = models.CharField(max_length=190)
    part_name = models.CharField(max_length=190)
    gmt_color_name = models.CharField(max_length=190)
    fabric_type_name = models.CharField(max_length=190)    
    fab_uom_name = models.CharField(max_length=190)
    fab_color_name = models.CharField(max_length=190)
    cut_width = models.DecimalField(max_digits=10, decimal_places=2, default=0)   
    cut_width_uom = models.CharField(max_length=190)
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

        