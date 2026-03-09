from django.db import models


class MesFabricGodownMas(models.Model):
    """
        fabric godown master
    """

    id = models.AutoField(primary_key=True)

    name = models.CharField(max_length=150)

    short_name = models.CharField(max_length=50)

    unit_id = models.IntegerField()

    active = models.BooleanField(default=True) 
    
    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = "mes_fabric_godown_mas"
        indexes = [
            models.Index(fields=["name", "active"]),
        ]

    def __str__(self):
        return self.name
