import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from core.mixins.user_mixin import UserMixin
from core.models import Tenant
from apps.client_user.paginators.common.pagination import MasterPagination

from apps.maintanance.models import (
    Asset, MaintenanceRequest, TechnicianMaster, ChecklistMaster,
    AssetChecklistMapping, ChecklistExecution, ChecklistExecutionItem, ChecklistFaultHistory, ActivityLog
)
from apps.maintanance.serializers.checklist_serializers import ChecklistExecutionSerializer


# Helpers

_mixin = UserMixin()

def _get_tenant(request):
    """Return the Tenant object for the current request by decoding the JWT Authorization header."""
    user, _ = _mixin.get_user(request)
    if user and hasattr(user, 'tenant'):
        return user.tenant
    return Tenant.objects.first()


def _log_activity(tenant, user_label, action, module, record_id, description):
    try:
        ActivityLog.objects.create(
            tenant=tenant,
            user=user_label,
            action=action,
            module=module,
            record_id=record_id,
            description=description,
        )
    except Exception:
        pass


def _parse_body(request):
    """Parse JSON or FormData body safely."""
    ct = request.content_type or ''
    if 'application/json' in ct:
        try:
            return json.loads(request.body)
        except Exception:
            return {}
    data = {}
    for key in request.POST:
        data[key] = request.POST[key]
    return data


def _ok(data=None, message='Success', status=200):
    return JsonResponse({'status': True, 'result': data, 'message': message}, status=status)


def _err(message='Error', errors=None, status=400):
    return JsonResponse({'status': False, 'message': message, 'errors': errors or {}}, status=status)


# APIs

@method_decorator(csrf_exempt, name='dispatch')
class AssetChecklistDetailsAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, asset_id):
        """
        GET /checklist/asset/{asset_id}/
        Fetches: asset details, maintenance history, previous faults, assigned checklist items, last maintenance date
        """
        tenant = _get_tenant(request)
        try:
            asset = Asset.objects.get(pk=asset_id, tenant=tenant, deleted_at__isnull=True)
        except Asset.DoesNotExist:
            return _err('Asset not found', status=404)

        # 1. Asset details
        asset_details = {
            'id': asset.id,
            'name': asset.name,
            'asset_id': asset.asset_tag,
            'location': asset.location.name if asset.location else 'N/A',
            'department': asset.department.name if asset.department else 'N/A',
            'machine_category': asset.category.name if asset.category else 'N/A',
            'model': asset.model.model_name if asset.model else 'N/A',
            'installation_date': asset.purchase_date or (asset.created_at.date() if asset.created_at else None),
            'current_status': asset.status
        }

        # 2. Maintenance History
        history = []
        execs = ChecklistExecution.objects.filter(asset=asset, tenant=tenant, is_active=True).order_by('-maintenance_date')
        for ex in execs:
            history.append({
                'id': ex.id,
                'date': ex.maintenance_date.isoformat() if ex.maintenance_date else None,
                'type': 'Checklist',
                'technician': ex.technician.name if ex.technician else 'N/A',
                'status': ex.status,
                'remarks': ex.remarks or ''
            })

        mrs = MaintenanceRequest.objects.filter(asset=asset, tenant=tenant, deleted_at__isnull=True).order_by('-created_at')
        for mr in mrs:
            history.append({
                'id': mr.id,
                'date': mr.created_at.date().isoformat() if mr.created_at else None,
                'type': 'Preventive' if mr.checklists.exists() else 'Corrective',
                'technician': mr.assigned_to.name if mr.assigned_to else 'N/A',
                'status': mr.status,
                'remarks': mr.description
            })
        history.sort(key=lambda x: x['date'] if x['date'] else '', reverse=True)

        # 3. Previous Faults / Breakdowns
        faults = []
        cfhs = ChecklistFaultHistory.objects.filter(checklist_execution__asset=asset, tenant=tenant).order_by('-breakdown_date')
        for cfh in cfhs:
            faults.append({
                'title': cfh.fault_title,
                'description': cfh.fault_description or '',
                'date': cfh.breakdown_date.isoformat() if cfh.breakdown_date else None,
                'resolution': cfh.resolution_action or '',
                'downtime': cfh.downtime_duration or '',
                'resolved_by': cfh.resolved_by.name if cfh.resolved_by else 'N/A'
            })

        # Add corrective requests as faults
        for mr in mrs:
            if not mr.checklists.exists():
                resolution_summary = ''
                resolved_by_name = 'N/A'
                if hasattr(mr, 'resolution') and mr.resolution:
                    resolution_summary = mr.resolution.resolution_summary
                    if mr.resolution.resolved_by:
                        resolved_by_name = mr.resolution.resolved_by.name
                faults.append({
                    'title': mr.defect_type.name if mr.defect_type else 'Equipment Defect',
                    'description': mr.description,
                    'date': mr.created_at.date().isoformat() if mr.created_at else None,
                    'resolution': resolution_summary,
                    'downtime': 'N/A',
                    'resolved_by': resolved_by_name
                })
        faults.sort(key=lambda x: x['date'] if x['date'] else '', reverse=True)

        # 4. Assigned Checklist Items
        assigned_checklists = []
        mappings = AssetChecklistMapping.objects.filter(asset=asset, is_active=True, tenant=tenant, deleted_at__isnull=True)
        if mappings.exists():
            assigned_checklists = [m.checklist for m in mappings]
        elif asset.category:
            assigned_checklists = ChecklistMaster.objects.filter(asset_category=asset.category, status='Active', tenant=tenant, deleted_at__isnull=True)

        items = []
        for cl in assigned_checklists:
            items.append({
                'id': cl.id,
                'label': cl.name,
                'checked': False,
                'remarks': ''
            })

        # Fallback if no master checklists configured yet
        if not items:
            default_items = [
                'Lubrication Checked',
                'Motor Inspection Completed',
                'Belt Alignment Verified',
                'Safety Guard Checked',
                'Temperature Verified',
                'Wiring Inspection Done',
                'Hydraulic Fluid Level Checked',
                'Vibration & Noise Assessed'
            ]
            for i, label in enumerate(default_items, start=1):
                items.append({
                    'id': i,
                    'label': label,
                    'checked': False,
                    'remarks': ''
                })

        data = {
            'asset': asset_details,
            'maintenance_history': history,
            'previous_faults': faults,
            'assigned_checklist_items': items,
            'last_maintenance_date': asset.last_maintenance_date.isoformat() if asset.last_maintenance_date else None
        }
        return _ok(data=data, message='Asset checklist details fetched')


@method_decorator(csrf_exempt, name='dispatch')
class ChecklistExecutionCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """
        POST /checklist/create/
        Creates checklist execution and saves nested items and faults
        """
        tenant = _get_tenant(request)
        data = _parse_body(request)

        user, _ = _mixin.get_user(request)

        serializer = ChecklistExecutionSerializer(data=data)
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        execution = serializer.save(
            tenant=tenant,
            created_by=user,
            updated_by=user
        )

        # Update asset maintenance dates
        asset = execution.asset
        asset.last_maintenance_date = execution.maintenance_date
        if execution.next_maintenance_date:
            asset.next_maintenance_date = execution.next_maintenance_date
        asset.save(update_fields=['last_maintenance_date', 'next_maintenance_date'])

        # Auto-create checklist fault history if faults_identified has text
        if execution.faults_identified:
            ChecklistFaultHistory.objects.get_or_create(
                tenant=tenant,
                checklist_execution=execution,
                fault_title=f"Fault on {execution.maintenance_date}",
                defaults={
                    'fault_description': execution.faults_identified,
                    'breakdown_date': execution.maintenance_date,
                    'resolution_action': execution.recommended_actions or 'Pending Review',
                    'downtime_duration': 'N/A',
                    'resolved_by': execution.technician
                }
            )

        _log_activity(
            tenant,
            user.first_name if user else 'System',
            'CREATE',
            'Checklist Execution',
            execution.id,
            f"Checklist Execution {execution.checklist_execution_id} created for asset {asset.asset_tag}"
        )

        return _ok(
            data=ChecklistExecutionSerializer(execution).data,
            message='Checklist execution recorded successfully',
            status=201
        )


@method_decorator(csrf_exempt, name='dispatch')
class ChecklistExecutionUpdateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def put(self, request, pk):
        """
        PUT /checklist/update/{id}/
        """
        tenant = _get_tenant(request)
        try:
            execution = ChecklistExecution.objects.get(pk=pk, tenant=tenant, is_active=True)
        except ChecklistExecution.DoesNotExist:
            return _err('Checklist execution not found', status=404)

        data = _parse_body(request)
        user, _ = _mixin.get_user(request)

        serializer = ChecklistExecutionSerializer(execution, data=data, partial=True)
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        updated_execution = serializer.save(updated_by=user)

        # Update asset maintenance dates
        asset = updated_execution.asset
        asset.last_maintenance_date = updated_execution.maintenance_date
        if updated_execution.next_maintenance_date:
            asset.next_maintenance_date = updated_execution.next_maintenance_date
        asset.save(update_fields=['last_maintenance_date', 'next_maintenance_date'])

        _log_activity(
            tenant,
            user.first_name if user else 'System',
            'UPDATE',
            'Checklist Execution',
            updated_execution.id,
            f"Checklist Execution {updated_execution.checklist_execution_id} updated"
        )

        return _ok(
            data=ChecklistExecutionSerializer(updated_execution).data,
            message='Checklist execution updated successfully'
        )


@method_decorator(csrf_exempt, name='dispatch')
class ChecklistExecutionListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        GET /checklist/list/
        List with pagination, sorting, filters, search
        """
        tenant = _get_tenant(request)
        qs = ChecklistExecution.objects.filter(tenant=tenant, is_active=True).select_related('asset', 'technician', 'checklist_master').order_by('-id')

        # Filters
        status = request.GET.get('status')
        if status:
            qs = qs.filter(status=status)

        asset_id = request.GET.get('asset_id')
        if asset_id:
            qs = qs.filter(asset_id=asset_id)

        priority = request.GET.get('priority')
        if priority:
            qs = qs.filter(priority=priority)

        # Search
        search = request.GET.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(checklist_execution_id__icontains=search) |
                Q(asset__name__icontains=search) |
                Q(asset__asset_tag__icontains=search) |
                Q(technician__first_name__icontains=search) |
                Q(technician__last_name__icontains=search)
            )

        paginator = MasterPagination()
        result_page = paginator.paginate_queryset(qs, request)
        serializer = ChecklistExecutionSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data, message='Checklist executions fetched successfully')


@method_decorator(csrf_exempt, name='dispatch')
class ChecklistExecutionDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """
        GET /checklist/details/{id}/
        """
        tenant = _get_tenant(request)
        try:
            execution = ChecklistExecution.objects.prefetch_related('items', 'fault_history').get(pk=pk, tenant=tenant, is_active=True)
        except ChecklistExecution.DoesNotExist:
            return _err('Checklist execution not found', status=404)

        return _ok(
            data=ChecklistExecutionSerializer(execution).data,
            message='Checklist execution details fetched'
        )


@method_decorator(csrf_exempt, name='dispatch')
class ChecklistExecutionStatusAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def patch(self, request, pk):
        """
        PATCH /checklist/status/{id}/
        Body: { status }
        """
        tenant = _get_tenant(request)
        try:
            execution = ChecklistExecution.objects.get(pk=pk, tenant=tenant, is_active=True)
        except ChecklistExecution.DoesNotExist:
            return _err('Checklist execution not found', status=404)

        data = _parse_body(request)
        status = data.get('status')
        if not status:
            return _err('status is required')

        execution.status = status
        execution.save(update_fields=['status', 'updated_at'])

        user, _ = _mixin.get_user(request)
        _log_activity(
            tenant,
            user.first_name if user else 'System',
            'UPDATE',
            'Checklist Execution',
            execution.id,
            f"Checklist Execution {execution.checklist_execution_id} status updated to {status}"
        )

        return _ok(message=f'Status updated to {status}')
