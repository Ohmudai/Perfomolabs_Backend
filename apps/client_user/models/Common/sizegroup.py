from django.db import models


class SizeGroupMas(models.Model):
    name = models.CharField(max_length=255)
    size_id = models.CharField(max_length=255)
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = "size_group_mas"
        indexes = [
            models.Index(fields=["id"], name="idx_sizegroup_id"),
            models.Index(fields=["status"], name="idx_sizegroup_status"),
        ]

    def __str__(self):
        return self.name