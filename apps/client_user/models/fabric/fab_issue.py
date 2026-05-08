from django.db import models
from django.utils import timezone


class FabIssueMas(models.Model):
    issue_no = models.CharField(max_length=50, unique=True)
    req_id = models.IntegerField()
    total_issue = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.issue_no


class FabIssueChild(models.Model):
    fab_issue_mas = models.ForeignKey(
        FabIssueMas,
        on_delete=models.CASCADE,
        related_name='rolls'
    )

    roll_id = models.IntegerField()
    rack_id = models.IntegerField()
    fabric_id = models.IntegerField()
    color_id = models.IntegerField()

    roll_no = models.CharField(max_length=50)
    roll_wt = models.DecimalField(max_digits=10, decimal_places=3)

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)


class MesLayEntry(models.Model):
    qr_id = models.IntegerField()
    roll_no = models.CharField(max_length=50)

    no_of_ply = models.IntegerField()
    used_end_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    unused_end_bit = models.DecimalField(max_digits=10, decimal_places=3, default=0)

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    updated_by = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'mes_lay_entry'
        unique_together = ('qr_id', 'roll_no')

    def __str__(self):
        return self.roll_no    