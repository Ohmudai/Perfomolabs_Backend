from django.db import models

class PartyMas(models.Model):
    name = models.CharField(max_length=60)
    status = models.BooleanField(default=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)

    class Meta:
        db_table = 'party_mas'
        indexes = [
            models.Index(fields=['status'], name='idx_party_status'),
        ]

    def __str__(self):
        return self.name