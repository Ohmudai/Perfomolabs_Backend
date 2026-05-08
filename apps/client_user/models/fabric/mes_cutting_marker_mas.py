from django.db import models

from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
class MesCuttingMarkerMas(models.Model):


    style = models.ForeignKey( MesStyleMasModel, on_delete=models.PROTECT,db_column='style_id')
    gmt_color = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='gmt_color_id', related_name='mk_gmt_color')
    fabric = models.ForeignKey(MesFabricMasModel, on_delete=models.PROTECT,db_column='fabric_id')
    fabric_color = models.ForeignKey(ColorMas, on_delete=models.PROTECT,db_column='fab_color_id',related_name='mk_fab_color')
    part = models.ForeignKey(MesPartMasModel, on_delete=models.PROTECT,db_column='part_id',related_name='mk_part')

   
    id = models.AutoField(primary_key=True)
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_cutting_marker_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
