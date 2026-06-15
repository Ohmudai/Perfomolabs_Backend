from django.db import models
from core.models.company_subscriptions import CompanySubscription
from core.models.subscription_plans import SubscriptionPlan


class SubscriptionCycle(models.Model):
    company_subscription = models.ForeignKey(
        CompanySubscription,
        on_delete=models.CASCADE,
        related_name="cycles"
    )

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT
    )

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)