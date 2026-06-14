from datetime import datetime

from django.db import connection, transaction
from django.db.models import Max, F, Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.db.models.functions import Coalesce
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.client_user.models.fabric.order_entry import CbrEntry, CbrEntryEmblishDet
from apps.client_user.models.fabric.capacity_entry import CapacityEntry
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry
from apps.client_user.models.fabric.emblish_capacity_entry_det import MesEmblishCapacityEntryDet
from apps.client_user.serializers.fabric.order_entry_serializer import CbrEntrySerializer, CbrEntryEmblishDetSerializer

from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin
from django.core.paginator import Paginator
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.models.Common.merchandiser_mas import MerchantMas
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from django.db.models import Q
from apps.client_user.models.Common.fabric_type import FabricTypeMas
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas
from apps.client_user.models.Common import UomMas

# Import models for PO entry tables
from apps.client_user.models.fabric.cbr_po_sizewise import (
    CbrPoSizewise,   
)
from apps.client_user.models.fabric.cbr_po_details import (CbrPoDetails)
from apps.client_user.models.fabric.cbr_po_clrwise import (CbrPoClrwise)
# Import models used in delete


import json


# =====================================================
# 1. ORDER ENTRY SAVE (CREATE / UPDATE)
# =====================================================
from apps.client_user.utils.spaces import SpacesService


class OrderEntrySaveAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            raw_data = request.data.get('value')
            data = json.loads(raw_data) if raw_data else dict(request.data)

            raw_id = data.get('id')
            save_id = int(raw_id) if str(raw_id).strip() not in ('', 'null', 'None', '0') and raw_id else None

            # ---------------- Nullable Fields ----------------
            nullable_fk_fields = [
                'style_type_id',
                'season_id',
                'buyer_style_id',
                'gray_fabric_type_id',
                'sustain_fab_id',
                'booking_acc_id',
                'buyer_dept_id',
                'revised_ex_factory_date',
            ]

            for field in nullable_fk_fields:
                if data.get(field) in ('', 'null', 0, '0', None):
                    data[field] = None

            # ---------------- Multi Select ----------------
            for field in ['emplishment_id', 'fabric_type_id']:
                val = data.get(field)
                if isinstance(val, list):
                    data[field] = ','.join(str(v) for v in val)
                elif val is None:
                    data[field] = ''

            data['created_by'] = '1'
            data['updated_by'] = '1'
            data['session_id'] = '1'

            spaces_service = SpacesService()

            # =========================================================
            # UPDATE
            # =========================================================
            if save_id:

                try:
                    instance = CbrEntry.objects.get(id=save_id, tenant_id=tenant_id)
                except CbrEntry.DoesNotExist:
                    return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

                # ---------------- Upload Image ----------------
                cbr_img_base64 = data.get('style_image_base64', '')

                if cbr_img_base64 and 'base64' in cbr_img_base64:
                    old_url = instance.cbr_img_url
                    if old_url:
                        try:
                            old_key = old_url.split(settings.DO_SPACES_CDN_URL + '/')[1]
                            spaces_service.delete(old_key)
                        except Exception:
                            pass

                    img_data = spaces_service.upload_base64(cbr_img_base64, tenant_id, 'cbr_entry')
                    data['cbr_img_url'] = img_data.get('url')

                if str(instance.revised_ex_factory_date) != str(data.get('revised_ex_factory_date', '')):
                    data['plan_revised'] = 0

                serializer = CbrEntrySerializer(instance, data=data, partial=True)

                if not serializer.is_valid():
                    return api_response('false', 1, 'error', 'Validation failed', serializer.errors, '')

                cbr_entry = serializer.save(updated_time=timezone.now())

                # ---------------- Capacity Update ----------------
                if (
                    data.get('allocate_type') == 'full'
                    and data.get('type') == 'inhouse'
                ):
                    month         = data.get('month')
                    pre_month     = data.get('pre_month')
                    cmp_id        = data.get('cmp_id')
                    order_qty     = int(data.get('order_qty', 0))
                    pre_order_qty = int(data.get('pre_order_qty', 0))

                    if month != pre_month or order_qty != pre_order_qty:

                        if month != pre_month:
                            # Subtract from old month
                            CapacityEntry.objects.filter(
                                month=pre_month,
                                cmp_id=cmp_id,
                                tenant_id=tenant_id,
                            ).update(allotted_pcs=F('allotted_pcs') - pre_order_qty)

                            # Add to new month (upsert)
                            new_month_qs = CapacityEntry.objects.filter(
                                month=month,
                                cmp_id=cmp_id,
                                tenant_id=tenant_id,
                            )
                            if new_month_qs.exists():
                                new_month_qs.update(allotted_pcs=F('allotted_pcs') + order_qty)
                            else:
                                CapacityEntry.objects.create(
                                    month=month,
                                    cmp_id=cmp_id,
                                    allotted_pcs=order_qty,
                                    working_days=26,
                                    per_day_working_hrs=480,
                                    planned_machine=10,
                                    tenant_id=tenant_id,
                                )

                        else:
                            # Same month — apply the diff
                            diff = order_qty - pre_order_qty
                            CapacityEntry.objects.filter(
                                month=month,
                                cmp_id=cmp_id,
                                tenant_id=tenant_id,
                            ).update(allotted_pcs=F('allotted_pcs') + diff)

                # ---------------- Embellishment ----------------
                emblish_list = data.get('emblish_list', [])

                for item in emblish_list:
                    emb_data = {
                        'cbr_entry'     : cbr_entry.id,
                        'emblish_mas_id': item.get('emblish_mas_id'),
                        'per_garment'   : item.get('per_garment', 0),
                        'order_tot_qty' : item.get('order_tot_qty', 0),
                        'created_by'    : '1',
                        'updated_by'    : '1',
                        'session_id'    : '1',
                        'tenant'        : tenant_id,
                    }

                    item_id = item.get('id') or None

                    if item_id:
                        try:
                            emb_instance = CbrEntryEmblishDet.objects.get(id=item_id)
                            emb_ser = CbrEntryEmblishDetSerializer(emb_instance, data=emb_data, partial=True)
                        except CbrEntryEmblishDet.DoesNotExist:
                            emb_ser = CbrEntryEmblishDetSerializer(data=emb_data)
                    else:
                        emb_ser = CbrEntryEmblishDetSerializer(data=emb_data)

                    if not emb_ser.is_valid():
                        return api_response('false', 1, 'error', 'Embellishment validation failed', emb_ser.errors, '')

                    emb_ser.save()

                    diff_qty = (
                        int(item.get('order_tot_qty', 0))
                        - int(item.get('pre_order_tot_qty', 0))
                    )

                    _add_allotted_capacity(
                        data.get('month'),
                        item.get('emblish_mas_id'),
                        diff_qty,
                        tenant_id,
                    )

                return api_response('true', 0, 'success', 'CBR ENTRY Updated!', '', '')

            # =========================================================
            # CREATE
            # =========================================================
            else:

                if CbrEntry.objects.filter(style_id=data.get('style_id'), tenant_id=tenant_id).exists():
                    return api_response('true', 1, 'error', 'Style No Already Exists In Order Entry!', '', '')

                max_cbr = (
                    CbrEntry.objects.filter(tenant_id=tenant_id)
                    .aggregate(max_no=Max('cbr_no'))['max_no'] or 0
                )
                data['cbr_no'] = max_cbr + 1

                # ---------------- Upload Image ----------------
                cbr_img_base64 = data.get('style_image_base64', '')
                if cbr_img_base64 and 'base64' in cbr_img_base64:
                    img_data = spaces_service.upload_base64(cbr_img_base64, tenant_id, 'cbr_entry')
                    data['cbr_img_url'] = img_data.get('url')

                serializer = CbrEntrySerializer(data=data)

                if not serializer.is_valid():
                    return api_response('false', 1, 'error', 'Validation failed', serializer.errors, '')

                cbr_entry = serializer.save(
                    tenant_id=tenant_id,
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                )

                # ---------------- Embellishment ----------------
                emblish_list = data.get('emblish_list', [])

                for item in emblish_list:
                    emb_data = {
                        'cbr_entry'     : cbr_entry.id,
                        'emblish_mas_id': item.get('emblish_mas_id'),
                        'per_garment'   : item.get('per_garment', 0),
                        'order_tot_qty' : item.get('order_tot_qty', 0),
                        'created_by'    : '1',
                        'updated_by'    : '1',
                        'session_id'    : '1',
                        'tenant'        : tenant_id,
                    }

                    emb_ser = CbrEntryEmblishDetSerializer(data=emb_data)

                    if not emb_ser.is_valid():
                        return api_response('false', 1, 'error', 'Embellishment validation failed', emb_ser.errors, '')

                    emb_ser.save()

                    _add_allotted_capacity(
                        data.get('month'),
                        item.get('emblish_mas_id'),
                        item.get('order_tot_qty', 0),
                        tenant_id,
                    )

                return api_response('true', 0, 'success', 'CBR ENTRY Saved!', data['cbr_no'], '')

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 2. ORDER ENTRY LIST (paginated)
# =====================================================
class OrderEntryListAPI(APIView, UserMixin):

    def post(self, request):
        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        current_user_id, error = self.get_current_user(request)
        UserConfig = PlUserConfigModel.objects.get(user_id=current_user_id, tenant_id=tenant_id)

        if UserConfig.pl_admin == False:
            queryset = (
                CbrEntry.objects
                .filter(completed=0, tenant_id=tenant_id)
                .filter(
                    Q(merchant_id=UserConfig.merchant_id) |
                    Q(mm_id=UserConfig.mm_id)
                )
                .order_by('-id')
            )
        else:
            queryset = CbrEntry.objects.filter(completed=0, tenant_id=tenant_id).order_by('-id')

            sort_model = post_data.get('sortModel', [])

            sort_mapping = {
                'cbr_no'      : 'cbr_no',
                'style_no'    : 'style__name',
                'buyer_name'  : 'buyer__name',
                'merchant_name': 'merchant__name',
                'mm_name'     : 'mm__name',
                'order_qty'   : 'order_qty',
                'order_value' : 'order_value',
                'ord_rec_date': 'ord_rec_date',
                'shipment_via': 'shipment_via',
            }

            if sort_model:
                col_id = sort_model[0].get('colId')
                sort   = sort_model[0].get('sort')
                field  = sort_mapping.get(col_id)
                if field:
                    queryset = queryset.order_by(field if sort == 'asc' else f'-{field}')
            else:
                queryset = queryset.order_by('-id')

            search = post_data.get('search')
            if search:
                queryset = queryset.filter(
                    Q(cbr_no__icontains=search) |
                    Q(style__name__icontains=search) |
                    Q(mm__name__icontains=search) |
                    Q(merchant__name__icontains=search) |
                    Q(buyer_style__name__icontains=search) |
                    Q(buyer__name__icontains=search)
                )

        page      = int(post_data.get('page', 1))
        page_size = post_data.get('page_size', 20)
        paginator = Paginator(queryset, page_size)

        result_page = paginator.get_page(page)
        serializer  = CbrEntrySerializer(result_page, many=True)

        return api_response('false', queryset.count(), '', '', serializer.data, '', 200)


# =====================================================
# 3. ORDER ENTRY DETAIL
# =====================================================
def parse_array_fields(data, fields):
    for field in fields:
        val = data.get(field)
        if val:
            data[field] = [v.strip() for v in str(val).split(',') if v.strip()]
        else:
            data[field] = []
    return data


class OrderEntryDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            # ── Main CBR entry with related fields via ORM ────────────────
            entry = (
                CbrEntry.objects
                .filter(id=pk, tenant_id=tenant_id)
                .annotate(
                    style_no        =F('style__name'),
                    buyer_name      =F('buyer__name'),
                    mm_name         =F('mm__name'),
                    merchant_name   =F('merchant__name'),
                    season_name     =F('season__name'),
                    currency_code   =F('currency__name'),
                    buyer_dept_name =F('buyer_dept__name'),
                    style_type_name=F('style_type__name'), 
                    gray_fab_type   =F('gray_fabric_type__name'),
                    finish_fab_type =F('sustain_fab__name'),
                    book_acc        =F('booking_acc__name'),
                    buyer_style_name=F('buyer_style__name'),  # <-- changed
                )
                .values()   # returns all model fields + the annotated ones
                .first()
            )

            if not entry:
                return api_response('false', 1, 'error', 'Order Entry not found', '', '')

            data = dict(entry)
            for k, v in data.items():
                if hasattr(v, 'isoformat'):
                    data[k] = str(v)

            # ── Convert comma-separated fields to arrays ──────────────────
            data = parse_array_fields(data, ['fabric_type_id', 'emplishment_id'])

            fabric_names = FabricTypeMas.objects.filter(
                id__in=data.get('fabric_type_id', [])
            ).values_list('name', flat=True)
            data['fabric_type_name'] = ', '.join(fabric_names)

            emb_names = MesEmbellishmentMas.objects.filter(
                id__in=data.get('emplishment_id', [])
            ).values_list('name', flat=True)

            data['emplishment_name'] = ', '.join(emb_names)

            # ── Embellishment detail rows ─────────────────────────────────
            capacity_map = {
                x["emblish_mas_id"]: x
                for x in MesEmblishCapacityEntryDet.objects.filter(
                    tenant_id=tenant_id,
                    capacity_entry__month=data["month"]
                ).values(
                    "emblish_mas_id",
                    "allotted_capacity",
                    "month_capacity"
                )
            }

            emblish_qs = list(CbrEntryEmblishDet.objects.filter(
                        cbr_entry_id=pk,
                        tenant_id=tenant_id
                    ).values()
                )

            master_map = { x["id"]: x for x in MesEmbellishmentMas.objects.filter( tenant_id=tenant_id, status=1 ).values( "id", "name", "uom_id_id" ) } 
            
            uom_map = { x["id"]: x["name"] for x in UomMas.objects.filter( tenant_id=tenant_id, is_active=1 ).values("id", "name") }

            for row in emblish_qs:

                master = master_map.get(row["emblish_mas_id"])

                row["name"] = master["name"] if master else None
                row["uom_id"] = master["uom_id_id"] if master else None
                row["uom"] = uom_map.get(row["uom_id"])

                # Capacity details
                capacity = capacity_map.get(row["emblish_mas_id"], {})

                plannedqty = capacity.get("month_capacity") or 1
                allotted_capacity = capacity.get("allotted_capacity") or 0

                row["plannedqty"] = plannedqty
                row["allotted_capacity"] = allotted_capacity

                # PHP:
                # pre_order_tot_qty = order_tot_qty
                row["pre_order_tot_qty"] = row.get("order_tot_qty", 0)

                # PHP:
                # allotted_capacity - order_tot_qty
                row["pre_allotted_qty"] = (
                    allotted_capacity - row.get("order_tot_qty", 0)
                )

                # PHP:
                # round((($pre_allotted_qty + order_tot_qty) / plannedqty) * 100)
                row["allotted_per"] = round(
                    (
                        (
                            row["pre_allotted_qty"]
                            + row.get("order_tot_qty", 0)
                        )
                        / plannedqty
                    ) * 100
                ) if plannedqty else 0

            data["emblish_list"] = emblish_qs


            po_ids = list(
                CbrPoDetails.objects.filter(
                    cbr_id=pk,
                    tenant_id=tenant_id
                ).values_list('id', flat=True)
            )

            colors = CbrPoClrwise.objects.filter(
                po_id__in=po_ids,
                tenant_id=tenant_id
            ).select_related('color')

            sizes = CbrPoSizewise.objects.filter(
                po_id__in=po_ids,
                tenant_id=tenant_id
            ).select_related('size')

            size_columns = sorted(
                set(
                    sizes.values_list('size__name', flat=True)
                )
            )

            color_map = {}

            # Create color rows
            for clr in colors:
                color_map[clr.color_id] = {
                    "color": clr.color.name,
                    "sizes": {},
                    "total": 0
                }

            # Fill size quantities
            for row in sizes:

                color_id = row.color_id

                if color_id not in color_map:
                    continue

                size_name = row.size.name

                color_map[color_id]["sizes"][size_name] = (
                    color_map[color_id]["sizes"].get(size_name, 0)
                    + row.qty
                )

                color_map[color_id]["total"] += row.qty

            # Fill missing sizes with 0
            for color_row in color_map.values():
                for size in size_columns:
                    color_row["sizes"].setdefault(size, 0)

            data["sizeColumns"] = list(size_columns)
            data["colorSizeData"] = list(color_map.values())

            return api_response('false', 0, 'success', '', data, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 4. ORDER ENTRY DELETE
# =====================================================
class OrderEntryDeleteAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            CbrEntry.objects.filter(id=pk, tenant_id=tenant_id).delete()
            # TrPoEntry.objects.filter(cbr_id=pk, tenant_id=tenant_id).delete()
            CbrPoClrwise.objects.filter(cbr_id=pk, tenant_id=tenant_id).delete()
            CbrPoSizewise.objects.filter(cbr_id=pk, tenant_id=tenant_id).delete()

            return api_response('true', 0, 'success', 'Cbr Entry Deleted Successfully', '', '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 5. UNIT CAPACITY DETAIL
# =====================================================
class UnitCapacityDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk, cmp_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            # ── Fetch CBR month + qty ─────────────────────────────────────
            cbr = (
                CbrEntry.objects
                .filter(id=pk, tenant_id=tenant_id)
                .values('month', 'order_qty')
                .first()
            )
            if not cbr:
                return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

            month   = cbr['month']
            cbr_qty = cbr['order_qty'] or 0

            # ── Fetch capacity entry ──────────────────────────────────────
            cap = (
                CapacityEntry.objects
                .filter(month=month, cmp_id=cmp_id, tenant_id=tenant_id)
                .values('planned_pcs', 'allotted_pcs')
                .first()
            )

            # ── Check whether this order is already allocated to this unit ─
            unit_allocation = CbrEntry.objects.filter(
                id=pk, cmp_id=cmp_id, tenant_id=tenant_id
            ).count()

            act_plan    = (cap['planned_pcs']  or 0) if cap else 0
            allotted_raw= (cap['allotted_pcs'] or 0) if cap else 0

            planned_qty  = round(act_plan * 10 / 100) + act_plan   # 110 % of plan
            allotted_qty = (allotted_raw - cbr_qty) if unit_allocation > 0 else allotted_raw
            allotted_per = round((allotted_qty + cbr_qty) / planned_qty * 100, 2) if planned_qty != 0 else 0
            capacity     = planned_qty - allotted_qty - cbr_qty

            result = {
                'cbr_qty'     : cbr_qty,
                'act_plan'    : act_plan,
                'PlannedQty'  : planned_qty,
                'allottedQty' : allotted_qty,
                'allotted_per': allotted_per,
                'capacity'    : capacity,
            }

            return api_response('true', 0, '', '', result, '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 6. UPDATE UNIT ALLOCATION
# =====================================================
class UpdateUnitAllocationAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            post_data = request.data
            cbr_id    = post_data.get('id')
            cmp_id    = post_data.get('cmp_id')

            if str(post_data.get('unallocate', 'false')) == 'true':

                if post_data.get('allocate_type') == 'full' and post_data.get('type') == 'inhouse':
                    cbr = (
                        CbrEntry.objects
                        .filter(id=cbr_id, tenant_id=tenant_id)
                        .values('month', 'order_qty', 'approx_sam')
                        .first()
                    )
                    if cbr:
                        month             = cbr['month']
                        order_qty         = cbr['order_qty'] or 0
                        approx_sam        = cbr['approx_sam'] or 0
                        order_booking_min = order_qty * approx_sam

                        # TrCbrPoUnitDet.objects.filter(
                        #     cbr_id=cbr_id, tenant_id=tenant_id
                        # ).delete()

                        CapacityEntry.objects.filter(
                            month=month, cmp_id=cmp_id, tenant_id=tenant_id
                        ).update(
                            allotted_pcs=F('allotted_pcs') - order_qty,
                            booked_mins =F('booked_mins')  - order_booking_min,
                        )

                # Reset allocation fields on CBR entry
                CbrEntry.objects.filter(id=cbr_id, tenant_id=tenant_id).update(
                    cmp_id       =0,
                    party_id     =0,
                    allocate_type='',
                    type         ='',
                )

            else:
                # Update only the fields that are present in post_data
                allowed_fields = ['allocate_type', 'type', 'cmp_id', 'party_id']
                update_kwargs  = {f: post_data[f] for f in allowed_fields if f in post_data}

                if update_kwargs:
                    CbrEntry.objects.filter(id=cbr_id, tenant_id=tenant_id).update(**update_kwargs)

                if str(post_data.get('unitedit', 'true')) == 'false':
                    if post_data.get('allocate_type') == 'full' and post_data.get('type') == 'inhouse':
                        cbr = (
                            CbrEntry.objects
                            .filter(id=cbr_id, tenant_id=tenant_id)
                            .values('month', 'order_qty', 'approx_sam')
                            .first()
                        )
                        if cbr:
                            month             = cbr['month']
                            order_qty         = cbr['order_qty'] or 0
                            approx_sam        = cbr['approx_sam'] or 0
                            order_booking_min = order_qty * approx_sam

                            cap_qs = CapacityEntry.objects.filter(
                                month=month, cmp_id=cmp_id, tenant_id=tenant_id
                            )
                            if cap_qs.exists():
                                cap_qs.update(
                                    allotted_pcs=F('allotted_pcs') + order_qty,
                                    booked_mins =F('booked_mins')  + order_booking_min,
                                )
                            else:
                                CapacityEntry.objects.create(
                                    month              =month,
                                    cmp_id             =cmp_id,
                                    allotted_pcs       =order_qty,
                                    booked_mins        =order_booking_min,
                                    working_days       =26,
                                    per_day_working_hrs=480,
                                    tenant_id          =tenant_id,
                                )

                            # TrCbrPoUnitDet.objects.create(
                            #     month      =month,
                            #     cbr_id     =cbr_id,
                            #     cmp_id     =cmp_id,
                            #     booked_qty =order_qty,
                            #     booked_mins=order_booking_min,
                            #     tenant_id  =tenant_id,
                            # )

            return api_response('true', 0, 'success', 'Unit Allocation Updated!', '', '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# HELPERS
# =====================================================

def _save_cbr_image(folder, cbr_no, img_url):
    return {"url": img_url, "img_name": ""}


def _add_allotted_capacity(month, emblish_mas_id, order_tot_qty, tenant_id):
    """
    Update allotted capacity for the given month + embellishment, scoped to tenant.
    """

    print(month, emblish_mas_id, order_tot_qty, tenant_id)
    if not month or not emblish_mas_id:
        return

    try:
        entry = MesEmblishCapacityEntry.objects.get(month=month, tenant_id=tenant_id)
    except MesEmblishCapacityEntry.DoesNotExist:
        return

    MesEmblishCapacityEntryDet.objects.filter(
    capacity_entry_id=entry.id,
    emblish_mas_id=emblish_mas_id,
    tenant_id=tenant_id,
).update(
    allotted_capacity=
        Coalesce(F('allotted_capacity'), Value(0)) + order_tot_qty,

    bal_capacity=
        Coalesce(F('month_capacity'), Value(0))
        - (
            Coalesce(F('allotted_capacity'), Value(0))
            + order_tot_qty
        ),

    updated_time=timezone.now(),
)
   


# =====================================================
# 7. UPDATE PO ENTRY
# =====================================================
class UpdatePOEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            post_data        = request.data
            cbr_id           = post_data.get('cbr_id')
            po_qty           = post_data.get('po_qty')
            po_items         = post_data.get('po_items', [])
            removed_po_items = post_data.get('removed_po_items', [])
            user             = str(request.user)
            now              = timezone.now()

            def clean_date(val):
                if not val or str(val).strip() in ('', 'null', 'None', '0000-00-00'):
                    return None
                return val

            def clean_int(val, default=0):
                try:
                    return int(val) if val not in ('', None, 'null') else default
                except (ValueError, TypeError):
                    return default

            # ── Save PO Items ─────────────────────────────────────────────
            for item in po_items:
                item_id = item.get('id')

                buyer_ord_no    = item.get('buyer_ord_no',   '')
                buyer_ord_dt    = post_data.get('ord_rec_date')
                buyer_ex_fac_dt = post_data.get('ex_factory_date')
                po_no           = item.get('po_no',          '')
                po_ex_fac_dt    = clean_date(item.get('po_ex_fac_dt') or item.get('delivery_date'))
                destination      = item.get('destination',     '')
                buyer_name      = item.get('buyer_name',     '')
                buyer_id        = clean_int(item.get('buyer_id'))
                style_no        = item.get('style_no',       '')
                style_id        = clean_int(item.get('style_id'))
                style_type      = item.get('style_type',     '')
                total_ord_qty   = clean_int(item.get('total_ord_qty') or item.get('qty'))
                size_group_id   = clean_int(item.get('size_group_id'))

                po_defaults = dict(
                    buyer_ord_no   =buyer_ord_no,
                    buyer_ord_dt   =buyer_ord_dt,
                    destination   =destination,
                    buyer_ex_fac_dt=buyer_ex_fac_dt,
                    po_no          =po_no,
                    po_ex_fac_dt   =po_ex_fac_dt,
                    size_group_id   =size_group_id,
                    buyer_name     =buyer_name,
                    buyer_id       =buyer_id,
                    style_no       =style_no,
                    style_id       =style_id,
                    style_type     =style_type,
                    total_ord_qty  =total_ord_qty,
                    updated_time   =now,
                    updated_by     =user,
                )

                if item_id:
                    CbrPoDetails.objects.filter(id=item_id, tenant_id=tenant_id).update(**po_defaults)
                    po_id = item_id
                else:
                    po_obj = CbrPoDetails.objects.create(
                        cbr_id      =cbr_id,
                        tenant_id   =tenant_id,
                        created_time=now,
                        created_by  =user,
                        **po_defaults,
                    )
                    po_id = po_obj.id

                # ── Save Colors ───────────────────────────────────────────
                for color in item.get('colors', []):
                    clr_id      = color.get('id')
                    color_id    = clean_int(color.get('color_id'))
                    qty         = clean_int(color.get('qty'))
                    cut_ord_qty = clean_int(color.get('cut_ord_qty'))

                    clr_defaults = dict(
                        color_id   =color_id,
                        qty        =qty,
                        cut_ord_qty=cut_ord_qty,
                        updated_time=now,
                        updated_by =user,
                    )

                    if clr_id:
                        CbrPoClrwise.objects.filter(id=clr_id, tenant_id=tenant_id).update(**clr_defaults)
                        po_clrwise_id = clr_id
                    else:
                        clr_obj = CbrPoClrwise.objects.create(
                            po_id       =po_id,
                            tenant_id   =tenant_id,
                            created_time=now,
                            created_by  =user,
                            **clr_defaults,
                        )
                        po_clrwise_id = clr_obj.id

                    # ── Save Sizes ────────────────────────────────────────
                    for size in color.get('sizes', []):
                        size_id   = size.get('id')
                        s_size_id = clean_int(size.get('size_id'))
                        s_qty     = clean_int(size.get('qty'))
                        s_cut_qty = clean_int(size.get('cut_ord_qty'))

                        sz_defaults = dict(
                            size_id    =s_size_id,
                            qty        =s_qty,
                            cut_ord_qty=s_cut_qty,
                            updated_time=now,
                            updated_by =user,
                        )

                        if size_id:
                            CbrPoSizewise.objects.filter(id=size_id, tenant_id=tenant_id).update(**sz_defaults)
                        else:
                            CbrPoSizewise.objects.create(
                                po_id        =po_id,
                                po_clrwise_id=po_clrwise_id,
                                color_id     =color_id,
                                tenant_id    =tenant_id,
                                created_time =now,
                                created_by   =user,
                                **sz_defaults,
                            )

                    # ── Delete removed sizes ──────────────────────────────
                    removed_sizes = color.get('removed_sizes', [])
                    if removed_sizes:
                        CbrPoSizewise.objects.filter(
                            id__in=removed_sizes, tenant_id=tenant_id
                        ).delete()

                # ── Delete removed colors (+ their sizes) ─────────────────
                removed_colors = item.get('removed_colors', [])
                if removed_colors:
                    CbrPoSizewise.objects.filter(
                        po_clrwise_id__in=removed_colors, tenant_id=tenant_id
                    ).delete()
                    CbrPoClrwise.objects.filter(
                        id__in=removed_colors, tenant_id=tenant_id
                    ).delete()

            # ── Delete removed PO items ───────────────────────────────────
            if removed_po_items:
                CbrPoSizewise.objects.filter(po_id__in=removed_po_items, tenant_id=tenant_id).delete()
                CbrPoClrwise.objects.filter(po_id__in=removed_po_items, tenant_id=tenant_id).delete()
                CbrPoDetails.objects.filter(id__in=removed_po_items, tenant_id=tenant_id).delete()

            # ── Update PO qty on CBR ──────────────────────────────────────
            CbrEntry.objects.filter(id=cbr_id, tenant_id=tenant_id).update(po_qty=po_qty)

            return api_response('true', 0, 'success', 'PO Entry Saved', '', '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 8. GET PO ENTRY
# =====================================================

from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise


class GetPOEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id):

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

            cbr = (
                CbrEntry.objects
                .filter(
                    id=cbr_id,
                    tenant_id=tenant_id
                )
                .annotate(
                    mm_name=F('mm__name'),
                    buyer_name=F('buyer__name'),
                    buyer_style_name=F('buyer_style__name'),
                    merchant_name=F('merchant__name'),
                    style_name=F('style__name'),
                    currency_name=F('currency__name'),
                )
                .values(
                    'id',
                    'cbr_no',
                    'mm_id',
                    'merchant_id',
                    'ord_rec_date',
                    'buyer_id',
                    'buyer_dept_id',
                    'month',
                    'style_id',
                    'style_type_id',
                    'desc',
                    'season_id',
                    'fabric_type_id',
                    'emplishment_id',
                    'currency_id',
                    'order_qty',
                    'price',
                    'order_value',
                    'po_qty',
                    'buyer_style_id',
                    'ex_factory_date',

                    'mm_name',
                    'buyer_name',
                    'buyer_style_name',
                    'merchant_name',
                    'style_name',
                    'currency_name',
                )
                .first()
            )

            if not cbr:
                return api_response(
                    'false',
                    1,
                    'error',
                    'CBR not found',
                    '',
                    ''
                )

            data = dict(cbr)

            data['display_cbr_no'] = (
                f"{data.get('style_name', '')} / "
                f"{data.get('cbr_no', '')}"
            )

            po_items = list(
                CbrPoDetails.objects
                .filter(
                    cbr_id=cbr_id,
                    tenant_id=tenant_id
                )
                .values()
            )

            for item in po_items:

                po_id = item['id']

                item['qty'] = item['total_ord_qty']

                colors = list(
                    CbrPoClrwise.objects
                    .filter(
                        po_id=po_id,
                        tenant_id=tenant_id
                    )
                    .annotate(
                        color_name=F('color__name')
                    )
                    .values()
                )

                for color in colors:

                    sizes = list(
                        CbrPoSizewise.objects
                        .filter(
                            po_id=po_id,
                            po_clrwise_id=color['id'],
                            tenant_id=tenant_id
                        )
                        .annotate(
                            size_name=F('size__name')
                        )
                        .values()
                    )

                    for size in sizes:
                        if size.get('qty'):
                            size['qty'] = float(size['qty'])

                    color['sizes'] = sizes
                    color['removed_sizes'] = []

                item['colors'] = colors
                item['removed_colors'] = []

            data['po_items'] = po_items
            data['removed_po_items'] = []

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                data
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
# 9. GET PO SIZES
# =====================================================
class GetPOSizesAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, size_group_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            from apps.client_user.models.Common.sizegroup import SizeGroupMas
            from apps.client_user.models.Common.size import SizeMas

            size_group = (
                SizeGroupMas.objects
                .filter(id=size_group_id, tenant_id=tenant_id)
                .values('sizes')
                .first()
            )

            if not size_group:
                return api_response('false', 1, 'error', 'Size group not found', '', '')

            size_ids = [
                s.strip()
                for s in size_group['sizes'].split(',')
                if s.strip()
            ]

            data = [
                {
                    "value": size.id,
                    "name": size.name
                }
                for size in SizeMas.objects.filter(
                    id__in=size_ids,
                    tenant_id=tenant_id
                )
            ]

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )


        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')