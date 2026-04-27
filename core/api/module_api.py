from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone

from core.models.module import Module
from core.serializers.module_serializer import ModuleSerializer
from .tenant_api import TenantAPI


class ModuleAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        return TenantAPI().get_admin_user(request)

    def get(self, request, module_id=None):
        _, error = self.get_admin_user(request)
        if error:
            return error

        if module_id:
            module = Module.objects.filter(
                id=module_id,
                deleted_at__isnull=True
            ).first()

            if not module:
                return Response({"error": "Module not found"}, status=404)

            serializer = ModuleSerializer(module)
            return Response({"status": "success", "data": serializer.data})

        modules = Module.objects.filter(deleted_at__isnull=True)
        serializer = ModuleSerializer(modules, many=True)

        return Response({"status": "success", "data": serializer.data})

    def post(self, request):
        _, error = self.get_admin_user(request)
        if error:
            return error

        serializer = ModuleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        serializer.save()

        return Response({
            "status": "success",
            "data": serializer.data
        }, status=201)

    def put(self, request, module_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        module = Module.objects.filter(
            id=module_id,
            deleted_at__isnull=True
        ).first()

        if not module:
            return Response({"error": "Module not found"}, status=404)

        serializer = ModuleSerializer(module, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        serializer.save()

        return Response({
            "status": "success",
            "data": serializer.data
        })

    def delete(self, request, module_id):
        _, error = self.get_admin_user(request)
        if error:
            return error

        module = Module.objects.filter(
            id=module_id,
            deleted_at__isnull=True
        ).first()

        if not module:
            return Response({"error": "Module not found"}, status=404)

        module.deleted_at = timezone.now()
        module.is_active = False
        module.save()

        return Response({
            "status": "success",
            "message": "Module deleted"
        })