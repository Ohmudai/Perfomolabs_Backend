from django.db import models


class RollInspection(models.Model):
    """
        Roll Inspection Entry
    """

    id = models.AutoField(primary_key=True)

    # 🔹 Basic Details
    qr_id = models.IntegerField(null=True, blank=True)
    required_width = models.FloatField(null=True, blank=True)
    act_width = models.FloatField(null=True, blank=True)
    shade = models.CharField(max_length=10, null=True, blank=True)
    gsm = models.FloatField(null=True, blank=True)

    length = models.FloatField(null=True, blank=True)
    short_qty = models.FloatField(null=True, blank=True)

    # 🔹 Defects
    knot = models.IntegerField(default=0)
    thick_thin = models.IntegerField(default=0)
    rust = models.IntegerField(default=0)
    fly = models.IntegerField(default=0)
    missing = models.IntegerField(default=0)
    hole1 = models.IntegerField(default=0)
    hole2 = models.IntegerField(default=0)
    oil = models.IntegerField(default=0)

    # 🔹 Common Fields (same like your example)
    status = models.BooleanField(default=True)

    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "roll_inspection"
        indexes = [
            models.Index(fields=["shade", "status"]),
        ]

    def __str__(self):
        return f"RollInspection #{self.id}"