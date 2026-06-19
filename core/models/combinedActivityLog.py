from django.db import models


class CombinedActivityLog(models.Model):

    id = models.CharField(
        max_length=50,
        primary_key=True
    )


    log_type = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    user = models.CharField(
        max_length=191,
        null=True,
        blank=True
    )

    module = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    action = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    description = models.TextField(
        null=True,
        blank=True
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        managed = False
        db_table = "combined_activity_logs"
        ordering = ["-created_at"]