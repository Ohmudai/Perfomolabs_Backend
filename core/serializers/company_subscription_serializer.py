from rest_framework import serializers
from core.models.company_subscriptions import CompanySubscription
from core.models.tenant import Tenant
from core.models.subscription_plans import SubscriptionPlan
from core.services.subscription_service import get_company_modules
from core.models.menu_group import  MenuGroupModel as CoreMenuGroup
class TenantSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tenant
        fields = '__all__'
class SubscriptionPlanDetailSerializer(serializers.ModelSerializer):

    class Meta:
        model = SubscriptionPlan
        fields = [
            'name',
            'price',
            'duration_days',
            'max_users'
        ]

class CompanySubscriptionSerializer(serializers.ModelSerializer):
 

    tenant_detail = TenantSerializer(source='tenant', read_only=True)
    subscription_plan_detail = SubscriptionPlanDetailSerializer(source='subscription_plan', read_only=True)
    modules = serializers.SerializerMethodField()
    custom_modules_access = serializers.PrimaryKeyRelatedField(
    queryset=CoreMenuGroup.objects.all(),
    many=True,
    required=False
        )
    class Meta:
        model = CompanySubscription
        fields = [
            'id',
            'tenant',
            'subscription_plan',
            'tenant_detail',
            'subscription_plan_detail',
            'start_date',
            'end_date',
             'modules',
             'custom_modules_access',
            'is_active',
            'remarks',
            'created_by',
            'created_at',
            'updated_at',
            'updated_by',
            'deleted_at'
        ]

    def get_modules(self, obj):

        modules = get_company_modules(obj)

        return [
            {
                "id": m.id,
                "name": m.name
            }
            for m in modules
        ]
    def create(self, validated_data):

        modules = validated_data.pop('custom_modules_access', None)

        company_subscription = CompanySubscription.objects.create(**validated_data)

        if modules:
            company_subscription.modules_access.set(modules)

        return company_subscription
    def update(self, instance, validated_data):

        modules = validated_data.pop('custom_modules_access', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if modules is not None:
            instance.modules_access.set(modules)

        return instance