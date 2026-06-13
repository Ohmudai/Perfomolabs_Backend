from django.db import models

from core.models.user.users import User
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from apps.client_user.models.Common.merchandiser_mas import MerchantMas

class PlUserConfigModel(models.Model):

    id = models.AutoField(primary_key=True)

    res_ids = models.CharField(max_length=150,blank=True)
    instant_team_ids = models.CharField(max_length=150, blank=True)
    pl_admin = models.BooleanField(default=True) 
    
    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_by = models.IntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="user")
    reporting_to = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="reporting_to")
    mm = models.ForeignKey(MarketingManagerMas, on_delete=models.PROTECT,null=True, blank=True,related_name="mm")
    merchant = models.ForeignKey(MerchantMas, on_delete=models.PROTECT,null=True, blank=True,related_name="merchant")


    class Meta:
        db_table = "pl_user_config"
        indexes = [
            models.Index(fields=["user_id"]),
        ]

    def __str__(self):
        return str(self.user_id)
