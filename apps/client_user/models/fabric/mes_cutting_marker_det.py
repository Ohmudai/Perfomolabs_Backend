from django.db import models

from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas


class MesCuttingMarkerDet(models.Model):    
    
    marker_mas = models.ForeignKey(MesCuttingMarkerMas, on_delete=models.CASCADE,db_column='marker_mas_id', related_name='marker_list')

    id = models.AutoField(primary_key=True)
    marker_name = models.CharField(max_length= 100, blank=False) 
    total = models.IntegerField(blank=False) 
    cons = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    ley_length = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)       
    total_plies = models.IntegerField(blank=False) 
    total_fab_required = models.DecimalField(max_digits=10, decimal_places=3, default=0.000)    
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_marker_det"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return self.id
