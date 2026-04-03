from django.db import models

class UomMas(models.Model):
    name = models.CharField(max_length=191)
    decimal = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    class Meta:
        db_table = 'uom_mas'
        indexes = [
            models.Index(fields=['is_active'], name='idx_uom_status'),
        ]

    def __str__(self):
        return self.name