from django.db import models


class MesEmblishCapacityEntry(models.Model):
    """
        embellishment capacity entry
    """

    id = models.AutoField(primary_key=True)
    month = models.DateField()
    working_days = models.FloatField()

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "emblish_capacity_entry"
        indexes = [
            models.Index(fields=["month"], name="idx_emblish_capacity_month"),
        ]

    def __str__(self):
        return f"Emblish Capacity Entry - {self.month}"
