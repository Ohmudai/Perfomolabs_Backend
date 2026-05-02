from django.db import models


class SeasonMas(models.Model):
    name = models.CharField(max_length=60)
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    class Meta:
        db_table = "season"
        indexes = [
            models.Index(fields=["id"], name="idx_season_id"),
            models.Index(fields=["status"], name="idx_season_status"),
        ]

    def __str__(self):
        return self.name