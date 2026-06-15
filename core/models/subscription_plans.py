from django.db import models
from core.models.menu_group import  MenuGroupModel as CoreMenuGroup


class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=100)

    description = models.TextField(
        blank=True,
        null=True
    )

    max_users = models.IntegerField(default=1)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    duration_days = models.IntegerField(default=30)

    is_active = models.BooleanField(default=True)

    modules_access = models.ManyToManyField(
        CoreMenuGroup,
        blank=True,
        related_name="subscription_plans"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.name