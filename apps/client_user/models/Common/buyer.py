from django.db import models


class BuyerMas(models.Model):
    name = models.CharField(max_length=60)
    cmp_ids = models.JSONField(default=list)  # For multiple company IDs   
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)
    session_id = models.CharField(max_length=255, blank=True, default='')

    class Meta:
        db_table = "buyer_mas"
        indexes = [
            models.Index(fields=["status"], name="idx_buyer_status"),
        ]

    def __str__(self):
        return self.name