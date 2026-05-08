from rest_framework import serializers
from apps.client_user.models.fabric.capacity_entry import CapacityEntry
from apps.client_user.models.Common.company import CompanyMas


class CapacityEntrySerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='cmp_id.name', read_only=True)

    class Meta:
        model = CapacityEntry
        fields = "__all__"
