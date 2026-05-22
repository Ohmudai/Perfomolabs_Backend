from rest_framework import serializers
from apps.client_user.models.planner.pl_sample_cost import (
    PlSamplePcCostEntry,
)


class PlSamplePcCostEntrySerializer(serializers.ModelSerializer):

    class Meta:
        model = PlSamplePcCostEntry
        fields = [
            'id',
            'date',
            'type',
            'tailor_id',
            'style_no',
            'rate',
            'qty',
            'amount',
            'man_power',
            'man_power_cost',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
            'session_id',
        ]

        extra_kwargs = {
            'tenant': {'required': False},
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by': {'required': False},
            'updated_by': {'required': False},
            'session_id': {'required': False},
            'tailor_id': {'required': False},
            'style_no': {'required': False},
            'rate': {'required': False},
            'qty': {'required': False},
            'amount': {'required': False},
            'man_power': {'required': False},
            'man_power_cost': {'required': False},
        }

    def create(self, validated_data):
        return PlSamplePcCostEntry.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


