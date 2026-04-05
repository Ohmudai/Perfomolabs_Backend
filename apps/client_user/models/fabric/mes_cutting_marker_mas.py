from django.db import models


class MesCuttingMarkerMas(models.Model):
   
    id = models.AutoField(primary_key=True)
    style_id = models.IntegerField(blank=True) 
    color_id = models.IntegerField(blank=True) 
    fabric_id = models.IntegerField(blank=True) 
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)    
    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_cutting_marker_mas"
        indexes = [
            models.Index(fields=["id"]),
        ]

    def __str__(self):
        return str(self.id)
