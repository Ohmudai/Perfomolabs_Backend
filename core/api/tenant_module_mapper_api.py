from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone

from core.models import Tenant
from core.models.module import Module
from core.models.tenant_module_mapping import ModuleMapper
from core.serializers.tenant_module_serializer import ModuleMapperSerializer
from .tenant_api import TenantAPI 

class TenantModuleMapperAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        return TenantAPI().get_admin_user(request)

    def get(self, request, tenant_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if tenant_id:
            mappings = ModuleMapper.objects.filter(
                tenant_id=tenant_id
            ).select_related("module", "tenant")

        else:
            mappings = ModuleMapper.objects.all().select_related("module", "tenant")
        
        serializer = ModuleMapperSerializer(mappings, many=True)
        return Response({"status": "success", "data": serializer.data})

    def post(self, request, tenant_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if not tenant_id:
            return Response({"error": "tenant_id required"}, status=400)

        data = request.data.copy()
        data["tenant"] = tenant_id   

        if not Tenant.objects.filter(id=tenant_id, deleted_at__isnull=True).exists():
            return Response({"error": "Invalid tenant"}, status=404)
        
        serializer = ModuleMapperSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        exists = ModuleMapper.objects.filter(
            tenant_id=tenant_id,
            module_id=data.get("module")
        ).exists()

        if exists:
            return Response({"error": "Module already assigned"}, status=400)

        serializer.save()

        return Response({
            "status": "success",
            "data": serializer.data
        }, status=201)
    
    def put(self, request, tenant_id, mapping_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        mapping = ModuleMapper.objects.filter(
            id=mapping_id,
            tenant_id=tenant_id
        ).first()

        if not mapping:
            return Response({"error": "Mapping not found"}, status=404)

        serializer = ModuleMapperSerializer(mapping, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        serializer.save()

        return Response({
            "status": "success",
            "data": serializer.data
        })

    def delete(self, request, tenant_id, mapping_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        mapping = ModuleMapper.objects.filter(
            id=mapping_id,
            tenant_id=tenant_id
        ).first()

        if not mapping:
            return Response({"error": "Mapping not found"}, status=404)

        mapping.is_enabled = False
        mapping.save()
        return Response({
            "status": "success",
            "message": "Module disabled for tenant"
        })