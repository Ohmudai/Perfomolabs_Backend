from rest_framework import serializers
from apps.client_user.models.Common.currency import CurrencyMas


class CurrencySerializer(serializers.ModelSerializer):
    # Angular sends finYearRates
    finYearRates = serializers.JSONField(
        source='fin_year_rates',
        required=False
    )

    class Meta:
        model = CurrencyMas
        fields = [
            'id',
            'name',
            'status',
            'finYearRates',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by'
        ]
        read_only_fields = [
            'id',
            'created_time',
            'updated_time'
        ]

  