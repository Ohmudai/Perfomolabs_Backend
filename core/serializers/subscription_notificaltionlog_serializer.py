from rest_framework import serializers
from core.models.subscription_cycle import SubscriptionCycle
from core.models.company_subscriptions import CompanySubscription
from core.models.tenant import Tenant
from core.models.company import Company
from core.models.subscription_notification_log import NotificationLog
from core.models.subscription_plans import SubscriptionPlan


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model=SubscriptionPlan
        fields=[
            'id',
            'name'
        ]

class SubscriptionCycleSerializer(serializers.ModelSerializer): 
    plan_details =SubscriptionPlanSerializer(source='plan',read_only=True)
    class Meta:
        model = SubscriptionCycle 
        fields = '__all__'


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            'name',
            'email'
        ]


class TenantSerializer(serializers.ModelSerializer):
    company_detail = CompanySerializer(source='company', read_only=True)

    class Meta:
        model = Tenant
        fields = [
            'id',
            'company_detail'
        ]


class CompanySubscriptionSerializer(serializers.ModelSerializer):
    tenant_detail = TenantSerializer(source='tenant', read_only=True)

    class Meta:
        model = CompanySubscription
        fields = [
            'id',
            'tenant_detail'
        ]


class NotificationLogSerializer(serializers.ModelSerializer):
    company_subscription_detail = CompanySubscriptionSerializer(
        source='subscription_cycle.company_subscription',
        read_only=True
    )
    subscription_cycle_detail = SubscriptionCycleSerializer(source='subscription_cycle', read_only=True)

    class Meta:
        model = NotificationLog
        fields = fields = [
            'id',
            'notification_type',
            'message',
            'status',
            'created_at',
            'subscription_cycle',
            'subscription_cycle_detail',
            'company_subscription_detail'
        ]