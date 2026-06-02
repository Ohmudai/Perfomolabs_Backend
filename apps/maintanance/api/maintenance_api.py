"""
Maintenance Module – API Views
Follows the same patterns as asset_api.py (JsonResponse, AllowAny, csrf_exempt, UserMixin).
"""
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from core.models import Tenant
from core.mixins.user_mixin import UserMixin

from apps.maintanance.models import (
    Asset, MaintenanceRequest, TechnicianMaster, MaintenanceLog,
    MaintenanceAttachment, SparePart, MaintenancePartsUsage,
    MaintenanceResolution, ActivityLog, Notification,
    MaintenanceRequestChecklist, ChecklistMaster,
)
from apps.maintanance.serializers.maintenance_serializers import (
    MaintenanceRequestSerializer,
    TechnicianSerializer,
    MaintenanceLogSerializer,
    MaintenanceAttachmentSerializer,
    SparePartSerializer,
    MaintenancePartsUsageSerializer,
    MaintenanceResolutionSerializer,
    normalize_priority,
    normalize_status,
    MaintenanceRequestChecklistSerializer,
)


# Helpers

_mixin = UserMixin()

def _get_tenant(request):
    """Return the Tenant object for the current request by decoding the JWT Authorization header."""
    user, _ = _mixin.get_user(request)
    if user and hasattr(user, 'tenant'):
        return user.tenant
    # Fallback: return first tenant (mirrors asset_api.py pattern)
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
        pass  # Never let activity logging crash the main request


def _notify(user_label, message):
    try:
        Notification.objects.create(user=user_label, message=message)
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



# MAINTENANCE REQUEST – List & Create


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        GET /api/work-orders/
        Filters: status, asset_id, start_date, end_date
        """
        tenant = _get_tenant(request)
        qs = MaintenanceRequest.objects.filter(
            tenant=tenant,
            deleted_at__isnull=True
        ).select_related(
            'asset', 'asset__location', 'asset__department',
            'assigned_to', 'defect_type', 'resolution'
        ).prefetch_related(
            'logs', 'attachments', 'parts_usage'
        ).order_by('-created_at')

        status_filter = request.GET.get('status')
        asset_id = request.GET.get('asset_id')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        if status_filter:
            qs = qs.filter(status=normalize_status(status_filter))
        if asset_id:
            qs = qs.filter(asset_id=asset_id)
        if start_date:
            qs = qs.filter(created_at__date__gte=start_date)
        if end_date:
            qs = qs.filter(created_at__date__lte=end_date)

        serializer = MaintenanceRequestSerializer(qs, many=True, context={'request': request})
        return _ok(data=serializer.data, message='Work orders fetched successfully')

    def post(self, request):
        """
        POST /api/work-orders/
        Body: { asset_id, defect_type_input, description, priority }
        """
        data = _parse_body(request)

        # Map defect_type (plain string from frontend) → defect_type_input for serializer
        if 'defect_type' in data and 'defect_type_input' not in data:
            data['defect_type_input'] = data.pop('defect_type')

        tenant = _get_tenant(request)
        if not tenant:
            return _err('Tenant not configured', status=500)

        serializer = MaintenanceRequestSerializer(data=data, context={'request': request})
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors, status=400)

        instance = serializer.save(tenant=tenant)

        _log_activity(tenant, 'system', 'CREATE', 'Maintenance', instance.id,
                      f'Work Order {instance.request_number} created')

        return _ok(
            data=MaintenanceRequestSerializer(instance, context={'request': request}).data,
            message=f'Work Order {instance.request_number} created successfully',
            status=201
        )



#  MAINTENANCE REQUEST – Retrieve / Update / Delete


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def _get_obj(self, request, pk):
        try:
            tenant = _get_tenant(request)
            return MaintenanceRequest.objects.select_related(
                'asset', 'asset__location', 'asset__department',
                'assigned_to', 'defect_type', 'resolution'
            ).prefetch_related(
                'logs', 'attachments', 'parts_usage'
            ).get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return None

    def get(self, request, pk):
        """GET /api/work-orders/<pk>/"""
        obj = self._get_obj(request, pk)
        if not obj:
            return _err('Work order not found', status=404)
        return _ok(
            data=MaintenanceRequestSerializer(obj, context={'request': request}).data,
            message='Work order fetched successfully'
        )

    def patch(self, request, pk):
        """PATCH /api/work-orders/<pk>/  – generic field update"""
        obj = self._get_obj(request, pk)
        if not obj:
            return _err('Work order not found', status=404)
        data = _parse_body(request)
        if 'defect_type' in data and 'defect_type_input' not in data:
            data['defect_type_input'] = data.pop('defect_type')
        serializer = MaintenanceRequestSerializer(obj, data=data, partial=True, context={'request': request})
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)
        serializer.save()
        return _ok(data=serializer.data, message='Work order updated')



# ASSIGN TECHNICIAN


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestAssignAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def patch(self, request, pk):
        """PATCH /api/work-orders/<pk>/assign/  Body: { technician_id }"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        data = _parse_body(request)
        technician_id = data.get('technician_id')
        if not technician_id:
            return _err('technician_id is required')

        try:
            technician = TechnicianMaster.objects.get(pk=technician_id, tenant=tenant, is_active=True)
        except TechnicianMaster.DoesNotExist:
            return _err('Technician not found', status=404)

        mr.assigned_to = technician
        mr.status = 'Assigned'
        mr.save(update_fields=['assigned_to', 'status', 'updated_at'])

        _notify(technician.name, f'You have been assigned to Work Order {mr.request_number}')
        _log_activity(tenant, 'system', 'UPDATE', 'Maintenance', mr.id,
                      f'Assigned technician {technician.name} to {mr.request_number}')

        return _ok(message=f'Technician {technician.name} assigned successfully')



# STATUS UPDATE


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestStatusAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    VALID_STATUSES = {'Open', 'Assigned', 'In Progress', 'Completed', 'Closed'}

    def patch(self, request, pk):
        """PATCH /api/work-orders/<pk>/status/  Body: { status }"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        data = _parse_body(request)
        raw_status = data.get('status', '')
        new_status = normalize_status(raw_status)

        if new_status not in self.VALID_STATUSES:
            return _err(f'Invalid status. Valid values: {list(self.VALID_STATUSES)}')

        mr.status = new_status
        mr.save(update_fields=['status', 'updated_at'])

        if mr.assigned_to:
            _notify(mr.assigned_to.name,
                    f'Work Order {mr.request_number} status updated to {new_status}')

        return _ok(message=f'Status updated to {new_status}')



# WORK LOGS (Notes + Time)


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestLogsAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """GET /api/work-orders/<pk>/logs/"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)
        logs = mr.logs.all().order_by('created_at')
        return _ok(data=MaintenanceLogSerializer(logs, many=True).data)

    def post(self, request, pk):
        """
        POST /api/work-orders/<pk>/logs/
        Body: { technician (id), work_notes, time_spent, status_update (optional) }
        """
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        tenant = _get_tenant(request)
        data = _parse_body(request)
        data['request'] = mr.id

        serializer = MaintenanceLogSerializer(data=data)
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        # Save triggers auto-status update in model.save()
        log = serializer.save(tenant=tenant, request=mr)

        # If status_update provided, sync request status
        if log.status_update:
            mr.status = log.status_update
            mr.save(update_fields=['status', 'updated_at'])

        return _ok(
            data=MaintenanceLogSerializer(log).data,
            message='Work log added successfully',
            status=201
        )



# ATTACHMENTS (Before/After Images, Documents)


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceAttachmentAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """GET /api/work-orders/<pk>/attachments/"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)
        attachments = mr.attachments.all()
        return _ok(data=MaintenanceAttachmentSerializer(attachments, many=True, context={'request': request}).data)

    def post(self, request, pk):
        """
        POST /api/work-orders/<pk>/attachments/
        Multipart: file, file_type (before|after|document)
        """
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        tenant = _get_tenant(request)
        data = request.POST.copy()
        data['request'] = mr.id

        serializer = MaintenanceAttachmentSerializer(
            data={**data, 'file': request.FILES.get('file')},
            context={'request': request}
        )
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        attachment = serializer.save(tenant=tenant, request=mr)
        return _ok(
            data=MaintenanceAttachmentSerializer(attachment, context={'request': request}).data,
            message='Attachment uploaded successfully',
            status=201
        )



# SPARE PARTS USAGE


@method_decorator(csrf_exempt, name='dispatch')
class MaintenancePartsUsageAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """GET /api/work-orders/<pk>/parts/"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)
        return _ok(data=MaintenancePartsUsageSerializer(mr.parts_usage.all(), many=True).data)

    def post(self, request, pk):
        """
        POST /api/work-orders/<pk>/parts/
        Body: { part (id), quantity_used }
        """
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        tenant = _get_tenant(request)
        data = _parse_body(request)
        data['request'] = mr.id

        serializer = MaintenancePartsUsageSerializer(data=data)
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        try:
            usage = serializer.save(tenant=tenant, request=mr)
        except Exception as e:
            return _err(str(e))

        return _ok(
            data=MaintenancePartsUsageSerializer(usage).data,
            message='Spare part usage recorded',
            status=201
        )



# CLOSE WORK ORDER (Resolution + Closure)


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestCloseAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def patch(self, request, pk):
        """
        PATCH /api/work-orders/<pk>/close/
        Body: { root_cause, resolution_summary }
        """
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.select_related('assigned_to').get(
                pk=pk, tenant=tenant, deleted_at__isnull=True
            )
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        if mr.status == 'Closed':
            return _err('Work order is already closed')

        data = _parse_body(request)
        resolution_summary = data.get('resolution_summary', '').strip()
        root_cause = data.get('root_cause', '').strip()

        if not resolution_summary:
            return _err('resolution_summary is required to close a work order')

        tenant = _get_tenant(request)

        # Create/update resolution record
        MaintenanceResolution.objects.update_or_create(
            request=mr,
            defaults={
                'tenant': tenant,
                'root_cause': root_cause,
                'resolution_summary': resolution_summary,
                'resolved_by': mr.assigned_to,
                'resolved_at': timezone.now(),
                'closure_confirmed': True,
            }
        )

        mr.status = 'Closed'
        mr.save(update_fields=['status', 'updated_at'])

        if mr.assigned_to:
            _notify(mr.assigned_to.name,
                    f'Work Order {mr.request_number} has been closed.')

        _log_activity(tenant, 'system', 'UPDATE', 'Maintenance', mr.id,
                      f'Work Order {mr.request_number} closed')

        return _ok(message='Work order closed successfully')



# MAINTENANCE HISTORY PER ASSET


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceHistoryAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, asset_id):
        """GET /api/assets/<asset_id>/maintenance-history/"""
        try:
            tenant = _get_tenant(request)
            asset = Asset.objects.get(pk=asset_id, tenant=tenant, deleted_at__isnull=True)
        except Asset.DoesNotExist:
            return _err('Asset not found', status=404)

        history = MaintenanceRequest.objects.filter(
            asset=asset, deleted_at__isnull=True
        ).select_related(
            'assigned_to', 'defect_type', 'resolution'
        ).order_by('-created_at')

        return _ok(
            data=MaintenanceRequestSerializer(history, many=True, context={'request': request}).data,
            message='Maintenance history fetched'
        )


# TECHNICIANS


@method_decorator(csrf_exempt, name='dispatch')
class TechnicianListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """GET /api/technicians/"""
        tenant = _get_tenant(request)
        technicians = TechnicianMaster.objects.filter(
            tenant=tenant,
            is_active=True, deleted_at__isnull=True
        ).order_by('first_name')
        return _ok(data=TechnicianSerializer(technicians, many=True).data)



# SPARE PARTS CATALOG


@method_decorator(csrf_exempt, name='dispatch')
class SparePartListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """GET /api/spare-parts/"""
        tenant = _get_tenant(request)
        parts = SparePart.objects.filter(
            tenant=tenant,
            is_active=True, deleted_at__isnull=True
        ).order_by('name')
        return _ok(data=SparePartSerializer(parts, many=True).data)



# MAINTENANCE REQUEST CHECKLIST UPDATE


@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceRequestChecklistUpdateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """GET /api/work-orders/<pk>/checklists/"""
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)
        
        checklists = mr.checklists.all().select_related('checklist_master', 'checklist_master__activity_template')
        return _ok(data=MaintenanceRequestChecklistSerializer(checklists, many=True).data)

    def post(self, request, pk):
        """
        POST /api/work-orders/<pk>/checklists/
        Body: [ { id, is_completed, notes } ] or { id, is_completed, notes }
        """
        try:
            tenant = _get_tenant(request)
            mr = MaintenanceRequest.objects.get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceRequest.DoesNotExist:
            return _err('Work order not found', status=404)

        user, _ = _mixin.get_user(request)
        data = _parse_body(request)
        if isinstance(data, dict):
            data = [data]

        updated_count = 0
        for item in data:
            item_id = item.get('id')
            if not item_id:
                continue
            try:
                cl = mr.checklists.get(pk=item_id)
                cl.is_completed = item.get('is_completed', cl.is_completed)
                cl.notes = item.get('notes', cl.notes)
                if cl.is_completed:
                    if not cl.completed_at:
                        cl.completed_at = timezone.now()
                    if user and not cl.completed_by:
                        cl.completed_by = user
                else:
                    cl.completed_at = None
                    cl.completed_by = None
                cl.save(update_fields=['is_completed', 'notes', 'completed_at', 'completed_by', 'updated_at'])
                updated_count += 1
            except MaintenanceRequestChecklist.DoesNotExist:
                pass

        _log_activity(tenant, 'system', 'UPDATE', 'Maintenance', mr.id,
                      f'Updated {updated_count} checklist items for {mr.request_number}')

        # Re-fetch and return updated list
        checklists = mr.checklists.all().select_related('checklist_master', 'checklist_master__activity_template')
        return _ok(
            data=MaintenanceRequestChecklistSerializer(checklists, many=True).data,
            message='Checklist updated successfully'
        )
