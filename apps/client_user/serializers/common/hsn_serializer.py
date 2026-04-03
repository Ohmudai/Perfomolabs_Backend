from rest_framework import serializers
from apps.client_user.models.Common.hsn import HsnMas


class HsnSerializer(serializers.ModelSerializer):
    session_id = serializers.CharField(required=False, allow_blank=True, default='')

    class Meta:
        model = HsnMas
        fields = [
            'id', 'name', 'hsn_code', 'igst_perc', 'cgst_perc', 'sgst_perc',
            'status', 'session_id', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate HSN code."""
        instance = self.instance
        errors = {}

        # Check duplicate HSN Code
        hsn_code = data.get('hsn_code', '').strip() if data.get('hsn_code') else ''
        if hsn_code:
            query = HsnMas.objects.filter(hsn_code__iexact=hsn_code)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['hsn_code'] = 'HSN with this Code already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data
