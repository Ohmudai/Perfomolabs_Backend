from django.db import models
from core.models.user.users import User
from apps.client_user.models.fabric.order_entry import CbrEntry


class PlOrderProgressMom(models.Model):
    date         = models.DateField()
    user         = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='pl_order_progress_mom'
    )
    cbr          = models.ForeignKey(
        CbrEntry,
        on_delete=models.CASCADE,
        related_name='pl_order_progress_mom'
    )
    type         = models.CharField(max_length=255, null=True, blank=True)
    notes = models.TextField()

    created_time = models.DateTimeField(null=True, blank=True)
    updated_time = models.DateTimeField(null=True, blank=True)

    created_by   = models.CharField(max_length=255, null=True, blank=True)
    updated_by   = models.CharField(max_length=255, null=True, blank=True)

    session_id   = models.CharField(max_length=255, null=True, blank=True)

    tenant       = models.ForeignKey(
        'core.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    class Meta:
        db_table = "pl_order_progress_mom"
        indexes = [
            models.Index(fields=["id"], name="idx_pl_order_prog_mom_id"),
            models.Index(fields=["user"], name="idx_pl_order_prog_mom_user_id"),
            models.Index(fields=["cbr"], name="idx_pl_order_prog_mom_cbr_id"),
            models.Index(fields=["date"], name="idx_pl_order_prog_mom_date"),
        ]

    def __str__(self):
        return f"PlOrderProgressMom {self.id} - {self.type}"