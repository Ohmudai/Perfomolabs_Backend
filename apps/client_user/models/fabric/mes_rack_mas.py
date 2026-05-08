from django.db import models


class MesRackMas(models.Model):
    """
        Rack Master
    """

    id = models.AutoField(primary_key=True)

    name = models.CharField(max_length=150)

    fabric_godown_id = models.IntegerField()

    req_lines = models.IntegerField()

    req_cols = models.IntegerField()
    
    capacity_per_pallet = models.IntegerField()

    status = models.BooleanField(default=True)

    created_by = models.CharField(max_length=150)

    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "mes_rack_mas"
        indexes = [
            models.Index(fields=["name", "status"]),
        ]

    def __str__(self):
        return self.name

class MesRackLineDetails(models.Model):

    id = models.AutoField(primary_key=True)

    rack_id = models.ForeignKey(
        MesRackMas,
        on_delete=models.CASCADE,
        db_column='rack_id',
        related_name='line_details'
    )

    rack_name = models.CharField(max_length=150)

    capacity = models.IntegerField(default=0)
    allotted = models.IntegerField(default=0)
    balance = models.IntegerField(default=0)

    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mes_rack_line_details"
        indexes = [
            models.Index(fields=["rack_id"]),
        ]

    def __str__(self):
        return self.rack_name

    def save(self, *args, **kwargs):
        self.balance = (self.capacity or 0) - (self.allotted or 0)
        super().save(*args, **kwargs)