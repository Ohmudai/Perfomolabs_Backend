"""
Maintenance Scheduler – API Views
===================================
Follows the exact same patterns as maintenance_api.py:
  JsonResponse, _ok/_err helpers, csrf_exempt, AllowAny, UserMixin, _get_tenant.

Endpoints implemented
----------------------
  GET/POST   /api/schedules/                        – list + create
  GET/PATCH  /api/schedules/<pk>/                   – detail + update
  DELETE     /api/schedules/<pk>/                   – soft-delete (sets deleted_at)
  GET        /api/schedules/<pk>/logs/              – execution history for a schedule
  GET        /api/schedule-logs/                    – all logs (with schedule_id filter)
  POST       /api/schedules/run-now/                – trigger scheduler immediately
  GET        /api/schedules/alerts/                 – overdue + upcoming alert payload
"""

import logging

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from core.mixins.user_mixin import UserMixin
from core.models import Tenant

from apps.maintanance.models import (
    MaintenanceSchedule,
    ScheduleLog,
    ActivityLog,
)
from apps.maintanance.serializers.schedule_serializers import (
    MaintenanceScheduleSerializer,
    ScheduleLogSerializer,
)
from apps.maintanance.services.schedule_service import (
    run_due_schedules,
    get_alert_payload,
    get_overdue_schedules,
    calculate_next_due_date,
)

logger = logging.getLogger(__name__)


# ── Shared helpers (mirrors maintenance_api.py exactly) ───────────────────────

_mixin = UserMixin()

def _get_tenant(request):
    """Return Tenant by decoding the JWT Authorization header (same as asset_api.py/masters.py)."""
    user, _ = _mixin.get_user(request)
    if user and hasattr(user, 'tenant'):
        return user.tenant
    return Tenant.objects.first()


def _ok(data=None, message='Success', status=200):
    return JsonResponse({'status': True, 'result': data, 'message': message}, status=status)


def _err(message='Error', errors=None, status=400):
    return JsonResponse({'status': False, 'message': message, 'errors': errors or {}}, status=status)


def _parse_body(request):
    import json
    ct = request.content_type or ''
    if 'application/json' in ct:
        try:
            return json.loads(request.body)
        except Exception:
            return {}
    return {k: v for k, v in request.POST.items()}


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


def _user_label(request):
    try:
        return request.user.email or str(request.user.id)
    except Exception:
        return 'system'


# ══════════════════════════════════════════════════════════════════════════════
# 1. SCHEDULE LIST & CREATE
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceScheduleListCreateAPI(APIView):
    """
    GET  /api/schedules/
        Filters: status, asset_id, frequency
        Returns schedule list with is_overdue flag computed per record.

    POST /api/schedules/
        Body: asset_id, frequency, next_due_date (optional), status (optional),
              priority, description, technician_id, defect_type_id
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        tenant = _get_tenant(request)
        qs = MaintenanceSchedule.objects.filter(
            tenant=tenant,
            deleted_at__isnull=True,
        ).select_related(
            'asset', 'assigned_technician', 'defect_type'
        ).order_by('-created_at')

        # ── Filters ────────────────────────────────────────────────────────────
        status_filter = request.GET.get('status')
        asset_id = request.GET.get('asset_id')
        frequency = request.GET.get('frequency')
        overdue_only = request.GET.get('overdue_only', '').lower() == 'true'

        if status_filter:
            qs = qs.filter(status=status_filter)
        if asset_id:
            qs = qs.filter(asset_id=asset_id)
        if frequency:
            qs = qs.filter(frequency=frequency.lower())
        if overdue_only:
            qs = qs.filter(status='Active', next_due_date__lt=timezone.now())

        serializer = MaintenanceScheduleSerializer(
            qs, many=True, context={'request': request}
        )
        return _ok(data=serializer.data, message='Schedules fetched successfully')

    def post(self, request):
        tenant = _get_tenant(request)
        if not tenant:
            return _err('Tenant not configured', status=500)

        data = _parse_body(request)
        serializer = MaintenanceScheduleSerializer(
            data=data, context={'request': request}
        )
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        instance = serializer.save(tenant=tenant)

        _log_activity(
            tenant, _user_label(request), 'CREATE',
            'MaintenanceScheduler', instance.id,
            f'Schedule created for asset {instance.asset.asset_tag} '
            f'({instance.frequency})',
        )

        return _ok(
            data=MaintenanceScheduleSerializer(instance, context={'request': request}).data,
            message='Maintenance schedule created successfully',
            status=201,
        )


# ══════════════════════════════════════════════════════════════════════════════
# 2. SCHEDULE DETAIL (Retrieve / Update / Soft-Delete)
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class MaintenanceScheduleDetailAPI(APIView):
    """
    GET    /api/schedules/<pk>/  – retrieve
    PATCH  /api/schedules/<pk>/  – partial update
    DELETE /api/schedules/<pk>/  – soft-delete (sets status=Cancelled + deleted_at)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def _get_obj(self, request, pk):
        try:
            tenant = _get_tenant(request)
            return MaintenanceSchedule.objects.select_related(
                'asset', 'assigned_technician', 'defect_type'
            ).get(pk=pk, tenant=tenant, deleted_at__isnull=True)
        except MaintenanceSchedule.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self._get_obj(request, pk)
        if not obj:
            return _err('Schedule not found', status=404)
        return _ok(
            data=MaintenanceScheduleSerializer(obj, context={'request': request}).data,
            message='Schedule fetched successfully',
        )

    def patch(self, request, pk):
        obj = self._get_obj(request, pk)
        if not obj:
            return _err('Schedule not found', status=404)

        data = _parse_body(request)

        # If frequency changed, recalculate next_due_date from now
        if 'frequency' in data and 'next_due_date' not in data:
            try:
                data['next_due_date'] = calculate_next_due_date(
                    data['frequency']
                ).isoformat()
            except ValueError as exc:
                return _err(str(exc))

        serializer = MaintenanceScheduleSerializer(
            obj, data=data, partial=True, context={'request': request}
        )
        if not serializer.is_valid():
            return _err('Validation failed', errors=serializer.errors)

        instance = serializer.save()

        _log_activity(
            _get_tenant(request), _user_label(request), 'UPDATE',
            'MaintenanceScheduler', instance.id,
            f'Schedule {instance.id} updated',
        )

        return _ok(
            data=MaintenanceScheduleSerializer(instance, context={'request': request}).data,
            message='Schedule updated successfully',
        )

    def delete(self, request, pk):
        obj = self._get_obj(request, pk)
        if not obj:
            return _err('Schedule not found', status=404)

        # Soft-delete: mark cancelled + set deleted_at
        obj.status = 'Cancelled'
        obj.deleted_at = timezone.now()
        obj.save(update_fields=['status', 'deleted_at', 'updated_at'])

        _log_activity(
            _get_tenant(request), _user_label(request), 'DELETE',
            'MaintenanceScheduler', obj.id,
            f'Schedule {obj.id} cancelled/deleted',
        )

        return _ok(message='Schedule deleted successfully')


# ══════════════════════════════════════════════════════════════════════════════
# 3. SCHEDULE EXECUTION LOGS
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class ScheduleLogsAPI(APIView):
    """
    GET /api/schedules/<pk>/logs/
        Execution history for a specific schedule.
        Filters: status
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        try:
            tenant = _get_tenant(request)
            schedule = MaintenanceSchedule.objects.get(
                pk=pk, tenant=tenant, deleted_at__isnull=True
            )
        except MaintenanceSchedule.DoesNotExist:
            return _err('Schedule not found', status=404)

        logs = ScheduleLog.objects.filter(
            schedule=schedule
        ).select_related('generated_request').order_by('-run_date')

        status_filter = request.GET.get('status')
        if status_filter:
            logs = logs.filter(status=status_filter)

        return _ok(
            data=ScheduleLogSerializer(logs, many=True).data,
            message='Execution history fetched successfully',
        )


# ══════════════════════════════════════════════════════════════════════════════
# 4. ALL SCHEDULE LOGS  (cross-schedule view)
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class AllScheduleLogsAPI(APIView):
    """
    GET /api/schedule-logs/
        All execution logs for the tenant.
        Filters: schedule_id, status, start_date, end_date
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        tenant = _get_tenant(request)

        logs = ScheduleLog.objects.filter(
            tenant=tenant
        ).select_related(
            'schedule', 'schedule__asset', 'generated_request'
        ).order_by('-run_date')

        # ── Filters ────────────────────────────────────────────────────────────
        schedule_id = request.GET.get('schedule_id')
        status_filter = request.GET.get('status')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        if schedule_id:
            logs = logs.filter(schedule_id=schedule_id)
        if status_filter:
            logs = logs.filter(status=status_filter)
        if start_date:
            logs = logs.filter(run_date__date__gte=start_date)
        if end_date:
            logs = logs.filter(run_date__date__lte=end_date)

        return _ok(
            data=ScheduleLogSerializer(logs, many=True).data,
            message='Schedule logs fetched successfully',
        )


# ══════════════════════════════════════════════════════════════════════════════
# 5. MANUAL TRIGGER (run scheduler now)
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class RunSchedulerNowAPI(APIView):
    """
    POST /api/schedules/run-now/
        Immediately triggers the scheduler for the current tenant.
        Returns execution summary.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant = _get_tenant(request)
        if not tenant:
            return _err('Tenant not configured', status=500)

        try:
            results = run_due_schedules(tenant=tenant)
        except Exception as exc:
            logger.exception("Manual scheduler trigger failed: %s", exc)
            return _err(f'Scheduler run failed: {str(exc)}', status=500)

        _log_activity(
            tenant, _user_label(request), 'UPDATE',
            'MaintenanceScheduler', None,
            f'Manual scheduler run: {results}',
        )

        return _ok(
            data=results,
            message=(
                f"Scheduler executed. "
                f"{results['success']} created, "
                f"{results['skipped']} skipped, "
                f"{results['failed']} failed."
            ),
        )


# ══════════════════════════════════════════════════════════════════════════════
# 6. ALERT PAYLOAD (overdue + upcoming)
# ══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name='dispatch')
class ScheduleAlertAPI(APIView):
    """
    GET /api/schedules/alerts/
        Returns two lists:
          - overdue   : Active schedules past their due date
          - upcoming  : Active schedules due within 2 days (configurable via ?days=N)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        tenant = _get_tenant(request)

        try:
            days = int(request.GET.get('days', 2))
        except (TypeError, ValueError):
            days = 2

        # Override service default with request param
        from apps.maintanance.services.schedule_service import get_upcoming_schedules
        overdue_qs = get_overdue_schedules(tenant=tenant)
        upcoming_qs = get_upcoming_schedules(days_ahead=days, tenant=tenant)

        def _fmt(s):
            return {
                'schedule_id': s.id,
                'asset_tag': s.asset.asset_tag,
                'asset_name': s.asset.name,
                'frequency': s.frequency,
                'next_due_date': s.next_due_date.isoformat(),
                'priority': s.priority,
                'assigned_technician': (
                    s.assigned_technician.name if s.assigned_technician else None
                ),
            }

        payload = {
            'overdue_count': overdue_qs.count(),
            'upcoming_count': upcoming_qs.count(),
            'overdue': [_fmt(s) for s in overdue_qs],
            'upcoming': [_fmt(s) for s in upcoming_qs],
        }

        return _ok(data=payload, message='Alert data fetched successfully')
