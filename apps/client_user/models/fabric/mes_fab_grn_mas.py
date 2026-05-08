from django.db import models
from apps.client_user.models.Common.party import PartyMas
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.fabric_type import MesFabricTypeMas
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.Common.uom import UomMas
from apps.client_user.models.fabric.mill import MesMillMasModel

class MesFabricGrnMas(models.Model):

    party_id = models.ForeignKey(PartyMas, on_delete=models.PROTECT,db_column='party_id', null=True, blank=True)
    style_id = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id', null=True, blank=True)
    fab_id = models.ForeignKey( MesFabricMasModel, on_delete=models.PROTECT,db_column='fab_id', null=True, blank=True)
    fab_type_id = models.ForeignKey( MesFabricTypeMas, on_delete=models.PROTECT,db_column='fab_type_id', null=True, blank=True)
    fab_color_id = models.ForeignKey( ColorMas, on_delete=models.PROTECT,db_column='fab_color_id', null=True, blank=True)
    mill_id = models.ForeignKey( MesMillMasModel, on_delete=models.PROTECT,db_column='mill_id', null=True, blank=True)
    uom_id = models.ForeignKey( UomMas, on_delete=models.PROTECT,db_column='uom_id', null=True, blank=True)
    w_uom_id = models.ForeignKey( UomMas, on_delete=models.PROTECT,db_column='w_uom_id', related_name='f_uom', null=True, blank=True)

    
    id = models.AutoField(primary_key=True)
    po_no = models.CharField(max_length=100,blank=True) 
    po_date = models.DateField(null=True, blank=True) 
    grn_party = models.CharField(max_length=100,blank=True) 
    style_no = models.CharField(max_length=100,blank=True)
    fab_name = models.CharField(max_length=100,blank=True)
    fab_type = models.CharField(max_length=100,blank=True)
    fab_color = models.CharField(max_length=100,blank=True)
    fab_mill = models.CharField(max_length=100,blank=True)
    fab_width = models.CharField(max_length=100,blank=True)
    uom = models.CharField(max_length=100,blank=True)
    lot_no = models.CharField(max_length=100,blank=True) 
    p_dc_no = models.CharField(max_length=100, null=True) 
    than_no = models.CharField(max_length=100, null=True) 
    grn_no = models.IntegerField(null=True, blank=True) 
    grn_date = models.DateField(null=True, blank=True) 
    no_of_thans = models.IntegerField(null=True, blank=True) 
    no_of_rolls = models.IntegerField(null=True, blank=True) 
    rack_allocation = models.IntegerField(null=True, blank=True) 
    total_qty = models.FloatField(default=0.000)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_fab_grn_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
