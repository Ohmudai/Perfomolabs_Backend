from rest_framework import serializers
from core.models.subscription_cycle import SubscriptionCycle
from core.models.subscription_notification_log import NotificationLog
class SubscriptionCycleSerializer(serializers.ModelSerializer):

    class Meta:
        model = SubscriptionCycle
        fields = '__all__'

class NotificationLogSerializer(serializers.ModelSerializer):
    subscriptioncycle_detail =SubscriptionCycleSerializer(source='subscription_cycle', read_only=True)
    class Meta:
        model=NotificationLog
        fields =[
            'id',
            'notification_type',
            'message',
            'status',
            'created_at',
            'subscriptioncycle_detail',
            'subscription_cycle_id'
        ]