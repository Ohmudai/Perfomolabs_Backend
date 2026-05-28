# apps/client_user/models/Common/activity_mas.py

from django.db import models
from core.models.user.users import User


class ActivityMas(models.Model):

    TYPE_CHOICES = [
        ('production',     'Production'),
        ('pre_production', 'Pre Production'),
        ('sourcing',       'Sourcing'),
    ]

    SOURCING_TYPE_CHOICES = [
        ('grey_fab',   'Gray Fabric'),
        ('finish_fab', 'Finish Fabric'),
        ('trims',      'Trims'),
    ]

    ACTIVITY_TYPE_CHOICES = [
        ('start_finish', 'Start & Finish'),
        ('finish_only',  'Finish Only'),
    ]

    ACTIVITY_BEHAVIOR_CHOICES = [
        ('normal',           'Normal'),
        ('internal_issue',   'Internal Issue'),
        ('internal_receipt', 'Internal Receipt'),
        ('close', 'Close'),
    ]

    name                 = models.CharField(max_length=120)
    responsible_id       = models.ForeignKey(
                               'ResponsibilityMas',
                               on_delete=models.SET_NULL,
                               null=True,
                               blank=True,
                               db_column='responsible_id' 
                           )
    type                 = models.CharField(max_length=30, choices=TYPE_CHOICES)
    sourcing_type        = models.CharField(max_length=30, choices=SOURCING_TYPE_CHOICES, null=True, blank=True)
    approval             = models.CharField(max_length=10, null=True, blank=True)   # yes / no
    activity_type        = models.CharField(max_length=20, choices=ACTIVITY_TYPE_CHOICES)
    key_activity         = models.BooleanField(default=False)
    activity_behavior    = models.CharField(max_length=30, choices=ACTIVITY_BEHAVIOR_CHOICES)
    instant_activity     = models.BooleanField(default=False)
    clr_wise_activity    = models.BooleanField(default=False)
    plan_days_edit_flg   = models.BooleanField(default=False)
    qty_required_on_scan = models.BooleanField(default=False)
    status               = models.BooleanField(default=True)    
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="act_tk_user")
    created_time         = models.DateTimeField()
    updated_time         = models.DateTimeField()
    created_by           = models.CharField(max_length=191)
    updated_by           = models.CharField(max_length=191)
    tenant               = models.ForeignKey(
                               'core.Tenant',
                               on_delete=models.CASCADE,
                               null=True,
                               blank=True
                           )

    class Meta:
        db_table = "activity_mas"
        indexes  = [
            models.Index(fields=["id"],     name="idx_activity_id"),
            models.Index(fields=["status"], name="idx_activity_status"),
        ]

    def __str__(self):
        return self.name