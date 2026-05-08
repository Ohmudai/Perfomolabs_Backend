from django.db import models
from core.models.user.users import ( User )

class MerchantMas(models.Model):
    name = models.CharField(max_length=60)
    users = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='users_id'
    )
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "merchandiser_mas"
        indexes = [
            models.Index(fields=["id"], name="idx_merchandiser_mas_id"),
            models.Index(fields=["status"], name="idx_merchandiser_mas_status"),
        ]

    def __str__(self):
        return self.name