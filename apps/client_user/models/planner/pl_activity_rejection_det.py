from django.db import models
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.models.Common.color import ColorMas
from core.models.user.users import User
from apps.client_user.models.planner.pl_activity_entry import PlActivityEntry


class PlActivityRejectionDet(models.Model):
    activity_entry      = models.ForeignKey(
        PlActivityEntry,
        on_delete=models.CASCADE,
        related_name='rejection_details'
    )

    plan_mas            = models.ForeignKey(
        PlPlanEntryMas,
        on_delete=models.CASCADE,
        related_name='rejection_details'
    )

    cbr                 = models.ForeignKey(
        CbrEntry,
        on_delete=models.CASCADE,
        related_name='activity_rejection_details'
    )

    user                = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activity_rejection_details'
    )

    activity            = models.ForeignKey(
        ActivityMas,
        on_delete=models.CASCADE,
        related_name='activity_rejection_details'
    )

    src_activity        = models.ForeignKey(
        ActivityMas,
        on_delete=models.SET_NULL,
        related_name='src_activity_rejection_details',
        null=True,
        blank=True
    )

    color               = models.ForeignKey(
        ColorMas,
        on_delete=models.SET_NULL,
        related_name='activity_rejection_details',
        null=True,
        blank=True
    )

    activity_behavior   = models.CharField(max_length=255)
    activity_type       = models.CharField(max_length=255)

    plan_st_date        = models.DateField()
    plan_end_date       = models.DateField()

    act_st_date         = models.DateField()
    act_end_date        = models.DateField()

    completed           = models.IntegerField()
    instant_task        = models.IntegerField()

    created_time        = models.DateTimeField()
    updated_time        = models.DateTimeField()

    created_by          = models.CharField(max_length=255)
    updated_by          = models.CharField(max_length=255)

    session_id          = models.CharField(max_length=255)

    class Meta:
        db_table = "pl_activity_rejection_det"
        indexes = [
            models.Index(fields=["id"], name="idx_rejection_det_id"),
            models.Index(fields=["activity_entry"], name="idx_rejection_activity_entry_id"),
            models.Index(fields=["plan_mas"], name="idx_rejection_plan_mas_id"),
            models.Index(fields=["cbr"], name="idx_rejection_cbr_id"),
            models.Index(fields=["activity"], name="idx_rejection_activity_id"),
        ]

    def __str__(self):
        return f"RejectionDet {self.id} - Plan {self.plan_mas_id}"