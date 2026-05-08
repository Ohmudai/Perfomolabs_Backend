from django.db import models


class MesGreyFabricTypeMas(models.Model):
    """
        fabric type master
    """

    id = models.AutoField(primary_key=True)

    name = models.CharField(max_length=150)

    active = models.BooleanField(default=True) 
    
    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_grey_fabric_type"
        indexes = [
            models.Index(fields=["name", "active"]),
        ]

    def __str__(self):
        return self.name
