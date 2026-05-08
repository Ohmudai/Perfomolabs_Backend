from django.db import models


class SizeMas(models.Model):
    name = models.CharField(max_length=60)
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    class Meta:
        db_table = "size_mas"
        indexes = [
            models.Index(fields=["id"], name="idx_size_id"),
            models.Index(fields=["status"], name="idx_size_status"),
        ]

    def __str__(self):
        return self.name