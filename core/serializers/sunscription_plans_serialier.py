from rest_framework import serializers
from core.models.subscription_plans import SubscriptionPlan
from core.models.menu_group import MenuGroupModel


class SubscriptionPlanSerializer(serializers.ModelSerializer):

    modules_access = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=MenuGroupModel.objects.all()
    )

    class Meta:
        model = SubscriptionPlan
        fields = [
            'id',
            'name',
            'description',
            'max_users',
            'price',
            'duration_days',
            'is_active',
            'modules_access',
            'created_at',
            'updated_at'
        ]