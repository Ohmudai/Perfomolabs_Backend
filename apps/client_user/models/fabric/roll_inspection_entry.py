from django.db import models

from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas

class RollInspectionEntry(models.Model):
    qr_id = models.IntegerField(null=True, blank=True)

    required_width = models.FloatField(null=True, blank=True)
    act_width = models.FloatField(null=True, blank=True)
    shade = models.CharField(max_length=10, null=True, blank=True)
    gsm = models.FloatField(null=True, blank=True)

    length = models.FloatField(null=True, blank=True)
    short_qty = models.FloatField(null=True, blank=True)
    actual_qty = models.FloatField(null=True, blank=True)
    rejected_qty = models.FloatField(null=True, blank=True)

    points = models.FloatField(null=True, blank=True)
    grade = models.CharField(max_length=10, null=True, blank=True)
    final_status = models.CharField(max_length=20, null=True, blank=True)

    status = models.BooleanField(default=True)

    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "roll_inspection_entry"

    def __str__(self):
        return f"RollInspection #{self.id}"

class RollInspectionEntryMas(models.Model):
    
    fab_grn_id = models.ForeignKey( MesFabricGrnMas, on_delete=models.CASCADE,db_column='fab_grn_id', related_name='grn_list')

    total_defects = models.FloatField(default=0)
    total_length = models.FloatField(default=0)
    points_per_100 = models.FloatField(default=0)
    act_width = models.FloatField(default=0)

    rec_roll = models.IntegerField(default=0)
    ins_roll = models.IntegerField(default=0)

    accepted_rolls = models.IntegerField(default=0)
    rejected_rolls = models.IntegerField(default=0)

    grade = models.CharField(max_length=10, null=True, blank=True)
    final_status = models.CharField(max_length=20, null=True, blank=True)

    status = models.BooleanField(default=True)

    created_by = models.CharField(max_length=150, null=True, blank=True)
    updated_by = models.CharField(max_length=150, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "roll_inspection_entry_mas"

    def __str__(self):
        return f"RollInspectionMas #{self.id}"