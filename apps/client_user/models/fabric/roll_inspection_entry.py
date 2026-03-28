from django.db import models


class RollInspectionEntry(models.Model):
    qr_id = models.IntegerField(null=True, blank=True)

    required_width = models.FloatField(null=True, blank=True)
    act_width = models.FloatField(null=True, blank=True)
    shade = models.CharField(max_length=10, null=True, blank=True)
    gsm = models.FloatField(null=True, blank=True)

    length = models.FloatField(null=True, blank=True)
    short_qty = models.FloatField(null=True, blank=True)

    status = models.BooleanField(default=True)

    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "roll_inspection_entry"

    def __str__(self):
        return f"RollInspection #{self.id}"