from django.db import models

from core.models.user.users import User
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.Common.company import CompanyMas

class PlCmpConfigModel(models.Model):

    id = models.AutoField(primary_key=True)
    
    weekly_holiday = models.IntegerField(null=True, blank=True)

    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    std_shift_mins = models.IntegerField(null=True, blank=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True) 

    first_activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True,related_name="first_activity")

    outward_person = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="outward_person")

    cmp = models.ForeignKey(CompanyMas, on_delete=models.PROTECT,null=True, blank=True,related_name="outward_person")



    class Meta:
        db_table = "pl_company_config"
        indexes = [
            models.Index(fields=["cmp"]),
        ]

    def __str__(self):
        return str(self.cmp)
