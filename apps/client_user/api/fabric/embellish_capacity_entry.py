from django.db import transaction
from django.db.models import F, Value, Q
from django.db.models.functions import Coalesce
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils import timezone
from datetime import datetime

from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin

# ── Import your models (adjust paths as needed) ──────────────────────────────
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry
from apps.client_user.models.fabric.emblish_capacity_entry_det import MesEmblishCapacityEntryDet

from datetime import datetime


import json


# =====================================================
# HELPER — serialize a model instance to plain dict
# =====================================================
def model_to_dict_safe(instance):
    result = {}
    for field in instance._meta.get_fields():
        try:
            val = getattr(instance, field.name)
            if hasattr(val, 'isoformat'):
                val = str(val)
            result[field.name] = val
        except AttributeError:
            pass
    return result


# =====================================================
# 1. GET EMBELLISHMENT MASTER LIST
# =====================================================
class GetEmblishMasterListAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:
            data = list(
                MesEmbellishmentMas.objects.select_related('uom_id')
                .filter(
                    status=1,
                    tenant_id=tenant_id
                )
                .values(
                    'name',
                    'uom_id',
                    emblish_mas_id=F('id'),                   
                    uom=F('uom_id__name')
                )
            )

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:
            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 2. ADD / UPDATE EMBELLISHMENT CAPACITY ENTRY
# =====================================================
class AddEmblishCapacityEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            data         = json.loads(request.data.get('value'))
            emblish_list = data.get('emblish_list', [])
            save_id      = data.get('id') or None

            if save_id:
                # ── Update existing header ──────────────────────────
                updated = MesEmblishCapacityEntry.objects.filter(
                    id=save_id,
                    tenant_id=tenant_id
                ).update(
                    working_days=data.get('working_days'),
                    month=data.get('month'),
                    updated_time=timezone.now()
                )
                capacity_entry_id = save_id

            else:
                # ── Insert new header ───────────────────────────────
                header = MesEmblishCapacityEntry.objects.create(
                    working_days=data.get('working_days'),
                    month=data.get('month'),
                    tenant_id=tenant_id,
                )
                capacity_entry_id = header.id

            # ── Detail lines ────────────────────────────────────────
            for line in emblish_list:
                line_id = line.get('id') or None

                if line_id:
                    MesEmblishCapacityEntryDet.objects.filter(
                        id=line_id,
                        tenant_id=tenant_id
                    ).update(
                        emblish_mas_id=line.get('emblish_mas_id'),
                        pd_capacity=line.get('pd_capacity', 0),
                        month_capacity=line.get('month_capacity', 0),
                        updated_time=timezone.now()
                    )
                else:
                    MesEmblishCapacityEntryDet.objects.create(
                        capacity_entry_id=capacity_entry_id,
                        emblish_mas_id=line.get('emblish_mas_id'),
                        pd_capacity=line.get('pd_capacity', 0),
                        month_capacity=line.get('month_capacity', 0),
                        tenant_id=tenant_id,
                    )

            msg = 'Emblishment Capacity Updated' if save_id else 'Emblishment Capacity Saved'
            return api_response('true', 0, 'success', msg, '', '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 3. LIST EMBELLISHMENT CAPACITY ENTRIES (paginated)
# =====================================================
from django.db.models import Q

class ListEmblishCapacityEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:
            try:
                page = int(request.data.get('page', 1))
                page_size = int(request.data.get('page_size', 10))
            except (ValueError, TypeError):
                page, page_size = 1, 10

            offset = (page - 1) * page_size
            month = request.data.get('month')

            filters = Q(tenant_id=tenant_id)

            if month and month not in ('', 'null'):
                filters &= Q(month=month)

            queryset = MesEmblishCapacityEntry.objects.filter(
                filters
            ).order_by('-id')

            total_count = queryset.count()

            rows = list(
                queryset.values(
                    *[
                        field.name
                        for field in MesEmblishCapacityEntry._meta.fields
                        if field.name != 'tenant'
                    ],
                    'tenant_id'
                )[offset:offset + page_size]
            )

            return api_response(
                'false',
                0,
                'success',
                '',
                {
                    'data': rows,
                    'rowCount': total_count,
                },
                {
                    'total': total_count,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total_count + page_size - 1) // page_size,
                }
            )

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 4. GET EMBELLISHMENT CAPACITY ENTRY (edit-load)
# =====================================================
class GetEmblishCapacityEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:

            # Header
            try:
                header = MesEmblishCapacityEntry.objects.get(
                    id=pk,
                    tenant_id=tenant_id
                )
            except MesEmblishCapacityEntry.DoesNotExist:
                return api_response(
                    'false',
                    1,
                    'error',
                    'Entry not found',
                    '',
                    ''
                )

            data = {
                field.name: getattr(header, field.name)
                for field in header._meta.fields
                if field.name != 'tenant'
            }
            data['tenant_id'] = header.tenant_id

            # Master List
            master_qs = MesEmbellishmentMas.objects.select_related(
                'uom_id'
            ).filter(
                status=1,
                tenant_id=tenant_id
            )

            # Detail Map
            det_map = {
                d.emblish_mas_id: d
                for d in MesEmblishCapacityEntryDet.objects.filter(
                    capacity_entry_id=pk,
                    tenant_id=tenant_id
                )
            }

            emblish_list = []

            for master in master_qs:
                det = det_map.get(master.id)

                emblish_list.append({
                    'emblish_mas_id': master.id,
                    'id': det.id if det else None,
                    'capacity_entry_id': det.capacity_entry_id if det else None,
                    'pd_capacity': det.pd_capacity if det else 0,
                    'month_capacity': det.month_capacity if det else 0,
                    'allotted_capacity': det.allotted_capacity if det else 0,
                    'bal_capacity': det.bal_capacity if det else 0,
                    'name': master.name,
                    'uom_id': master.uom_id_id,
                    'uom': master.uom_id.name if master.uom_id else None,
                })

            data['emblish_list'] = emblish_list

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 5. GET EMBELLISHMENT CAPACITY VIEW (read-only)
# =====================================================
class GetEmblishCapacityViewAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            # ── Header ──────────────────────────────────────────────
            try:
                header = MesEmblishCapacityEntry.objects.get(
                    id=pk,
                    tenant_id=tenant_id
                )
            except MesEmblishCapacityEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Entry not found', '', '')

            data = model_to_dict_safe(header)

            # ── Only saved detail lines ──────────────────────────────
            det_qs = MesEmblishCapacityEntryDet.objects.select_related(
                'emblish_mas',
                'emblish_mas__uom'
            ).filter(
                capacity_entry_id=pk,
                tenant_id=tenant_id
            )

            emblish_list = []
            for det in det_qs:
                row = model_to_dict_safe(det)
                row['name'] = det.emblish_mas.name if det.emblish_mas else None
                row['uom']  = det.emblish_mas.uom_id.name if det.emblish_mas and det.emblish_mas.uom_id else None
                emblish_list.append(row)

            data['emblish_list'] = emblish_list

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 6. GET EMBELLISHMENT CAPACITY DETAIL (for order/planning)
# =====================================================

class GetEmblishCapacityDetAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response(
                'false',
                1,
                'error',
                'Tenant identification failed',
                '',
                ''
            )

        try:

            emplishment_ids_raw = request.data.get('emplishment_id', '')
            month = request.data.get('month', '')

            try:
                if isinstance(emplishment_ids_raw, list):
                    id_list = [int(i) for i in emplishment_ids_raw]
                else:
                    id_list = [
                        int(i.strip())
                        for i in str(emplishment_ids_raw).split(',')
                        if i.strip()
                    ]
            except ValueError:
                return api_response(
                    'false',
                    1,
                    'error',
                    'Invalid emplishment_id',
                    '',
                    ''
                )

            if not id_list or not month:
                return api_response(
                    'false',
                    1,
                    'error',
                    'emplishment_id and month are required',
                    '',
                    ''
                )
            
             

            month_date = datetime.strptime(month, "%Y-%m-%d").date()

            det_qs = (
                MesEmblishCapacityEntryDet.objects
                .select_related(
                    'capacity_entry',
                    'emblish_mas',
                    'emblish_mas__uom_id'
                )
                .filter(
                    tenant_id=tenant_id,
                    capacity_entry__tenant_id=tenant_id,
                    emblish_mas_id__in=id_list
                )
                .extra(
                    where=["emblish_capacity_entry.month = %s"],
                    params=[str(month_date)]  # "2026-06-01" → properly quoted in SQL
                )
            )

            data = []

            for det in det_qs:

                plannedqty = (
                    det.month_capacity
                    if det.month_capacity and det.month_capacity > 0
                    else 1
                )

                allotted_capacity = det.allotted_capacity or 0

                data.append({
                    "emblish_mas_id": det.emblish_mas_id,

                    # PHP fields
                    "plannedqty": plannedqty,
                    "pre_allotted_qty": allotted_capacity,

                    # Additional useful fields
                    "allotted_capacity": allotted_capacity,
                    "pre_order_tot_qty": 0,
                    "allotted_per": 0,

                    # Master fields
                    "name": (
                        det.emblish_mas.name
                        if det.emblish_mas
                        else ''
                    ),
                    "uom": (
                        det.emblish_mas.uom_id.name
                        if det.emblish_mas
                        and det.emblish_mas.uom_id
                        else ''
                    )
                })

            # Fallback (same as PHP)
            if not data:

                fallback_qs = (
                    MesEmbellishmentMas.objects
                    .select_related('uom_id')
                    .filter(
                        tenant_id=tenant_id,
                        status=1,
                        id__in=id_list
                    )
                )

                data = []

                for emb in fallback_qs:
                    data.append({
                        "emblish_mas_id": emb.id,
                        "plannedqty": 0,
                        "pre_allotted_qty": 0,
                        "allotted_capacity": 0,
                        "pre_order_tot_qty": 0,
                        "allotted_per": 0,
                        "name": emb.name,
                        "uom": (
                            emb.uom_id.name
                            if emb.uom_id
                            else ''
                        )
                    })

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:
            import traceback
            print(traceback.format_exc())

            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 7. GET EMBELLISHMENT CAPACITY DATA BY MONTH
# =====================================================
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

class GetEmblishCapacityDataByMonthAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, month):
        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false',
                1,
                'error',
                'Tenant identification failed',
                '',
                ''
            )

        try:
            # Header
            try:
                header = MesEmblishCapacityEntry.objects.get(
                    month=month,
                    tenant_id=tenant_id
                )
            except MesEmblishCapacityEntry.DoesNotExist:
                return api_response(
                    'false',
                    0,
                    '',
                    '',
                    None,
                    ''
                )

            data = {
                "id": header.id,
                "month": header.month,
                "tenant_id": header.tenant_id,
            }

            # Detail List
            details = (
                MesEmblishCapacityEntryDet.objects
                .select_related(
                    "emblish_mas",
                    "emblish_mas__uom_id"
                )
                .filter(
                    capacity_entry_id=header.id,
                    tenant_id=tenant_id
                )
            )

            emblish_list = []

            for det in details:
                emblish_list.append({
                    "id": det.id,
                    "capacity_entry_id": det.capacity_entry_id,
                    "emblish_mas_id": det.emblish_mas_id,

                    "pd_capacity": det.pd_capacity,
                    "month_capacity": det.month_capacity,
                    "allotted_capacity": det.allotted_capacity,
                    "bal_capacity": det.bal_capacity,

                    "created_time": det.created_time,
                    "updated_time": det.updated_time,

                    "created_by": det.created_by,
                    "updated_by": det.updated_by,
                    "session_id": det.session_id,

                    "tenant_id": det.tenant_id,

                    # Extra fields
                    "name": det.emblish_mas.name if det.emblish_mas else None,

                    "uom": (
                        det.emblish_mas.uom_id.name
                        if det.emblish_mas and det.emblish_mas.uom_id
                        else None
                    )
                })

            data["emblish_list"] = emblish_list

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:
            import traceback
            print(traceback.format_exc())

            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )