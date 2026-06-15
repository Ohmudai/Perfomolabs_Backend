from django.db import models
from core.models.subscription_plans import SubscriptionPlan
from core.models.tenant import Tenant
from django.utils import timezone
from core.models.user.users import User
from core.models.menu_group import  MenuGroupModel as CoreMenuGroup


class CompanySubscription(models.Model):
    tenant= models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name='subscriptions')
    subscription_plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE, related_name='company_subscriptions')
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
   
    remarks = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_company_subscriptions')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_company_subscriptions')
    deleted_at = models.DateTimeField(null=True, blank=True)
    modules_access = models.ManyToManyField(
        CoreMenuGroup,
        blank=True,
        related_name="company_subscriptions"
    )

    def __str__(self):
        return f"{self.tenant.name} - {self.subscription_plan.name}"

