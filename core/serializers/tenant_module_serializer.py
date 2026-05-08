from rest_framework import serializers
from core.models.tenant_module_mapping import ModuleMapper


class ModuleMapperSerializer(serializers.ModelSerializer):
    module_name = serializers.CharField(source="module.name", read_only=True)
    module_code = serializers.CharField(source="module.code", read_only=True)
    tenant_name = serializers.CharField(source="tenant.name", read_only=True)

    class Meta:
        model = ModuleMapper
        fields = [
            "id",
            "tenant",
            "tenant_name",
            "module",
            "module_name",
            "module_code",
            "is_enabled",
            "start_date",
            "end_date",
        ]