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

    def validate(self, data):
        instance = self.instance
        errors = {}

        name = data.get('name', '').strip() if data.get('name') else ''

        if name:
            query = CurrencyMas.objects.filter(name__iexact=name)

            if instance:
                query = query.exclude(pk=instance.pk)

            if query.exists():
                errors['name'] = 'Currency with this Name already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data