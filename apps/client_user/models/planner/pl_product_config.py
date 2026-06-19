from django.db import models

from apps.client_user.models.Common.activity_mas import ActivityMas

class PlProductConfigModel(models.Model):

    id = models.AutoField(primary_key=True)

    ie_user_ids = models.CharField(max_length=150)
    fabric_dept_activity = models.CharField(max_length=150)
    mm_dept_activity = models.CharField(max_length=150)
    pattern_dept_activity = models.CharField(max_length=150)
    sampling_dept_activity = models.CharField(max_length=150)
    planner_user_ids = models.CharField(max_length=150)

    fho_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="c_fho_act")
    grey_booking_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="c_gb_act")
    preprod_last_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="c_ppl_act")
    tna_first_scr_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True, related_name="c_src_act")


    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)


    class Meta:
        db_table = "pl_product_config"
        indexes = [
            models.Index(fields=["tenant"]),
        ]

    def __str__(self):
        return str(self.tenant)
