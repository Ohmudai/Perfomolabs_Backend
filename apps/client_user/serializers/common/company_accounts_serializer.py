from rest_framework import serializers
from apps.client_user.models.Common.company_accounts import CompanyAccountsMas

class CompanyAccountsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyAccountsMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    