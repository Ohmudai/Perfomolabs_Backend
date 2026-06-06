from datetime import datetime

from django.db import connection, transaction
from django.db.models import Max
from django.utils import timezone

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
            return api_response(
                'false',
                1,
                'error',
                'Tenant identification failed',
                '',
                ''
            )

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
                    instance = CbrEntry.objects.get(
                        id=save_id,
                        tenant_id=tenant_id
                    )

                except CbrEntry.DoesNotExist:
                    return api_response(
                        'false',
                        1,
                        'error',
                        'CBR Entry not found',
                        '',
                        ''
                    )

                # ---------------- Upload Image ----------------
                cbr_img_base64 = data.get('style_image_base64', '')

                if cbr_img_base64 and 'base64' in cbr_img_base64:

                    old_url = instance.cbr_img_url

                    if old_url:
                        try:
                            old_key = old_url.split(
                                settings.DO_SPACES_CDN_URL + '/'
                            )[1]
                            spaces_service.delete(old_key)
                        except Exception:
                            pass

                    img_data = spaces_service.upload_base64(
                        cbr_img_base64,
                        tenant_id,
                        'cbr_entry'
                    )
                    data['cbr_img_url'] = img_data.get('url')

                if str(instance.revised_ex_factory_date) != str(
                    data.get('revised_ex_factory_date', '')
                ):
                    data['plan_revised'] = 0

                serializer = CbrEntrySerializer(
                    instance,
                    data=data,
                    partial=True
                )

                if not serializer.is_valid():
                    return api_response(
                        'false',
                        1,
                        'error',
                        'Validation failed',
                        serializer.errors,
                        ''
                    )

                cbr_entry = serializer.save(
                    updated_time=timezone.now()
                )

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

                        with connection.cursor() as cursor:

                            if month != pre_month:

                                cursor.execute(
                                    """
                                    UPDATE tr_capacity_entry
                                    SET allotted_pcs = allotted_pcs - %s
                                    WHERE month = %s
                                    AND cmp_id = %s
                                    AND tenant_id = %s
                                    """,
                                    [pre_order_qty, pre_month, cmp_id, tenant_id]
                                )

                                cursor.execute(
                                    """
                                    SELECT COUNT(*)
                                    FROM tr_capacity_entry
                                    WHERE month = %s
                                    AND cmp_id = %s
                                    AND tenant_id = %s
                                    """,
                                    [month, cmp_id, tenant_id]
                                )

                                cnt = cursor.fetchone()[0]

                                if cnt > 0:
                                    cursor.execute(
                                        """
                                        UPDATE tr_capacity_entry
                                        SET allotted_pcs = allotted_pcs + %s
                                        WHERE month = %s
                                        AND cmp_id = %s
                                        AND tenant_id = %s
                                        """,
                                        [order_qty, month, cmp_id, tenant_id]
                                    )
                                else:
                                    cursor.execute(
                                        """
                                        INSERT INTO tr_capacity_entry
                                        (
                                            month,
                                            cmp_id,
                                            allotted_pcs,
                                            working_days,
                                            per_day_working_hrs,
                                            planned_machine,
                                            tenant_id,
                                            created_time,
                                            updated_time
                                        )
                                        VALUES (%s,%s,%s,26,480,10,%s,NOW(),NOW())
                                        """,
                                        [month, cmp_id, order_qty, tenant_id]
                                    )

                            else:

                                diff = order_qty - pre_order_qty

                                cursor.execute(
                                    """
                                    UPDATE tr_capacity_entry
                                    SET allotted_pcs = allotted_pcs + %s
                                    WHERE month = %s
                                    AND cmp_id = %s
                                    AND tenant_id = %s
                                    """,
                                    [diff, month, cmp_id, tenant_id]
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

                    item_id = item.get('id') or None

                    if item_id:
                        try:
                            emb_instance = CbrEntryEmblishDet.objects.get(id=item_id)
                            emb_ser = CbrEntryEmblishDetSerializer(
                                emb_instance,
                                data=emb_data,
                                partial=True
                            )
                        except CbrEntryEmblishDet.DoesNotExist:
                            emb_ser = CbrEntryEmblishDetSerializer(data=emb_data)
                    else:
                        emb_ser = CbrEntryEmblishDetSerializer(data=emb_data)

                    if not emb_ser.is_valid():
                        return api_response(
                            'false',
                            1,
                            'error',
                            'Embellishment validation failed',
                            emb_ser.errors,
                            ''
                        )

                    emb_ser.save()

                    diff_qty = (
                        int(item.get('order_tot_qty', 0))
                        - int(item.get('pre_order_tot_qty', 0))
                    )

                    _add_allotted_capacity(
                        data.get('month'),
                        item.get('emblish_mas_id'),
                        diff_qty,
                        tenant_id
                    )

                return api_response(
                    'true',
                    0,
                    'success',
                    'CBR ENTRY Updated!',
                    '',
                    ''
                )

            # =========================================================
            # CREATE
            # =========================================================
            else:

                if CbrEntry.objects.filter(
                    style_id=data.get('style_id'),
                    tenant_id=tenant_id
                ).exists():
                    return api_response(
                        'true',
                        1,
                        'error',
                        'Style No Already Exists In Order Entry!',
                        '',
                        ''
                    )

                max_cbr = (
                    CbrEntry.objects.filter(
                        tenant_id=tenant_id
                    ).aggregate(
                        max_no=Max('cbr_no')
                    )['max_no'] or 0
                )

                data['cbr_no'] = max_cbr + 1

                # ---------------- Upload Image ----------------
                cbr_img_base64 = data.get('style_image_base64', '')

                if cbr_img_base64 and 'base64' in cbr_img_base64:
                    img_data = spaces_service.upload_base64(
                        cbr_img_base64,
                        tenant_id,
                        'cbr_entry'
                    )
                    data['cbr_img_url'] = img_data.get('url')

                serializer = CbrEntrySerializer(data=data)

                if not serializer.is_valid():
                    return api_response(
                        'false',
                        1,
                        'error',
                        'Validation failed',
                        serializer.errors,
                        ''
                    )

                cbr_entry = serializer.save(
                    tenant_id=tenant_id,
                    created_time=timezone.now(),
                    updated_time=timezone.now()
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
                        return api_response(
                            'false',
                            1,
                            'error',
                            'Embellishment validation failed',
                            emb_ser.errors,
                            ''
                        )

                    emb_ser.save()

                    _add_allotted_capacity(
                        data.get('month'),
                        item.get('emblish_mas_id'),
                        item.get('order_tot_qty', 0),
                        tenant_id
                    )

                return api_response(
                    'true',
                    0,
                    'success',
                    'CBR ENTRY Saved!',
                    data['cbr_no'],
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
# 2. ORDER ENTRY LIST (paginated)
# =====================================================



class OrderEntryListAPI(APIView,UserMixin):

    def post(self, request):

        post_data = request.data
     
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        current_user_id, error = self.get_current_user(request)
        UserConfig = PlUserConfigModel.objects.get(user_id=current_user_id, tenant_id= tenant_id)
        
        # getting reporing users

        if UserConfig.pl_admin == False :
             
            queryset = CbrEntry.objects.filter(completed=0, tenant_id = tenant_id).filter(Q(merchant_id=UserConfig.merchant_id) |
            Q(mm_id=UserConfig.mm_id)).order_by('-id')

        else : 

            queryset = CbrEntry.objects.filter(completed=0, tenant_id = tenant_id).order_by('-id')                

            sort_model = post_data.get('sortModel', [])

            sort_mapping = {
                'cbr_no': 'cbr_no',
                'style_no': 'style__name',
                'buyer_name': 'buyer__name',
                'merchant_name': 'merchant__name',
                'mm_name': 'mm__name',
                'order_qty': 'order_qty',
                'order_value': 'order_value',
                'ord_rec_date': 'ord_rec_date',
                'shipment_via': 'shipment_via',
            }

            if sort_model:
                col_id = sort_model[0].get('colId')
                sort = sort_model[0].get('sort')

                field = sort_mapping.get(col_id)

                if field:
                    queryset = queryset.order_by(
                        field if sort == 'asc' else f'-{field}'
                    )
            else:
                queryset = queryset.order_by('-id')

            search =  post_data.get('search')


            if search :
             queryset = queryset.filter(
                    Q(cbr_no__icontains=search) |
                    Q(style__name__icontains=search) |
                    Q(mm__name__icontains=search) |
                    Q(merchant__name__icontains=search) |
                    Q(buyer__name__icontains=search) 
                )

        page = int(post_data.get('page', 1))
        page_size = post_data.get('page_size', 20)
        paginator = Paginator(queryset, page_size)

        result_page = paginator.get_page(page)

        serializer = CbrEntrySerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)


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
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        ce.*,
                        s.name  AS style_no,
                        b.name  AS buyer_name,
                        mm.name AS mm_name,
                        m.name  AS merchant_name,
                        se.name AS season_name,
                        cu.name AS currency_code,
                        bud.name AS buyer_dept_name,
                        st.name AS style_type,
                        gft.name AS gray_fab_type,
                        ffm.name AS finish_fab_type,
                        cmpacc.name AS book_acc
                    FROM cbr_entry ce
                    LEFT JOIN order_style_no        s  ON s.id  = ce.style_id
                    LEFT JOIN buyer_mas              b  ON b.id  = ce.buyer_id
                    LEFT JOIN marketing_manager_mas  mm ON mm.id = ce.mm_id
                    LEFT JOIN merchandiser_mas        m  ON m.id  = ce.merchant_id
                    LEFT JOIN season                 se ON se.id = ce.season_id
                    LEFT JOIN currency_mas           cu ON cu.id = ce.currency_id
                    LEFT JOIN buyer_dept_mas           bud ON bud.id = ce.buyer_dept_id
                    LEFT JOIN style_type           st ON st.id = ce.style_type_id
                    LEFT JOIN gray_fabric_type_mas           gft ON gft.id = ce.gray_fabric_type_id
                    LEFT JOIN finish_fabric_mas           ffm ON ffm.id = ce.sustain_fab_id
                    LEFT JOIN company_accounts           cmpacc ON cmpacc.id = ce.booking_acc_id
                    WHERE ce.id = %s AND ce.tenant_id = %s
                """, [pk, tenant_id])

                cols = [c[0] for c in cursor.description]
                row  = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'Order Entry not found', '', '')

                data = dict(zip(cols, row))
                for k, v in data.items():
                    if hasattr(v, 'isoformat'):
                        data[k] = str(v)

                # ── Convert comma-separated fields to arrays ──────────────
                data = parse_array_fields(data, ['fabric_type_id', 'emplishment_id'])

                fabric_names = FabricTypeMas.objects.filter(
                    id__in=data.get('fabric_type_id', [])
                ).values_list('name', flat=True)

                data['fabric_type_name'] = ', '.join(fabric_names)

                # Embellishments
                emb_names = MesEmbellishmentMas.objects.filter(
                    id__in=data.get('emplishment_id', [])
                ).values_list('name', flat=True)

                data['emplishment_name'] = ', '.join(emb_names)

                cursor.execute("""
                    SELECT
                        ed.*,
                        em.name,
                        um.name AS uom
                    FROM cbr_entry_emblish_det ed
                    LEFT JOIN embellishment_mas em ON em.id = ed.emblish_mas_id
                    LEFT JOIN uom_mas            um ON um.id = em.uom_id
                    WHERE ed.cbr_entry_id = %s AND ed.tenant_id = %s
                """, [pk, tenant_id])

                det_cols = [c[0] for c in cursor.description]
                data['emblish_list'] = [dict(zip(det_cols, r)) for r in cursor.fetchall()]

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
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM cbr_entry WHERE id = %s AND tenant_id = %s",
                    [pk, tenant_id]
                )
                cursor.execute(
                    "DELETE FROM tr_po_entry WHERE cbr_id = %s AND tenant_id = %s",
                    [pk, tenant_id]
                )
                cursor.execute(
                    "DELETE FROM tr_po_clrwise WHERE cbr_id = %s AND tenant_id = %s",
                    [pk, tenant_id]
                )
                cursor.execute(
                    "DELETE FROM tr_po_sizewise WHERE cbr_id = %s AND tenant_id = %s",
                    [pk, tenant_id]
                )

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
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT month, order_qty FROM cbr_entry WHERE id = %s AND tenant_id = %s",
                    [pk, tenant_id]
                )
                row = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'CBR Entry not found', '', '')
                month, cbr_qty = row

            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT IFNULL(planned_pcs, 0), IFNULL(allotted_pcs, 0) "
                    "FROM tr_capacity_entry WHERE month = %s AND cmp_id = %s AND tenant_id = %s",
                    [month, cmp_id, tenant_id]
                )
                cap_row = cursor.fetchone()

            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM cbr_entry WHERE id = %s AND cmp_id = %s AND tenant_id = %s",
                    [pk, cmp_id, tenant_id]
                )
                unit_allocation = cursor.fetchone()[0]

            cbr_qty     = cbr_qty or 0
            act_plan    = cap_row[0] if cap_row else 0
            planned_qty = round(act_plan * 10 / 100) + act_plan  # 110% of plan

            allotted_raw = cap_row[1] if cap_row else 0
            allotted_qty = (allotted_raw - cbr_qty) if unit_allocation > 0 else allotted_raw

            allotted_per = round((allotted_qty + cbr_qty) / planned_qty * 100, 2) if planned_qty != 0 else 0
            capacity     = planned_qty - allotted_qty - cbr_qty

            result = {
                'cbr_qty':      cbr_qty,
                'act_plan':     act_plan,
                'PlannedQty':   planned_qty,
                'allottedQty':  allotted_qty,
                'allotted_per': allotted_per,
                'capacity':     capacity,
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
                    with connection.cursor() as cursor:
                        cursor.execute(
                            "SELECT month, order_qty, approx_sam FROM cbr_entry "
                            "WHERE id = %s AND tenant_id = %s",
                            [cbr_id, tenant_id]
                        )
                        row = cursor.fetchone()
                        if row:
                            month, order_qty, approx_sam = row
                            order_booking_min = (order_qty or 0) * (approx_sam or 0)

                            cursor.execute(
                                "DELETE FROM tr_cbr_po_unit_det "
                                "WHERE cbr_id = %s AND tenant_id = %s",
                                [cbr_id, tenant_id]
                            )
                            cursor.execute(
                                "UPDATE tr_capacity_entry "
                                "SET allotted_pcs = allotted_pcs - %s, booked_mins = booked_mins - %s "
                                "WHERE month = %s AND cmp_id = %s AND tenant_id = %s",
                                [order_qty, order_booking_min, month, cmp_id, tenant_id]
                            )

                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE cbr_entry SET cmp_id = 0, party_id = 0, allocate_type = '', type = '' "
                        "WHERE id = %s AND tenant_id = %s",
                        [cbr_id, tenant_id]
                    )

            else:
                fields    = ['allocate_type', 'type', 'cmp_id', 'party_id']
                set_parts = [f"{f} = %s" for f in fields if f in post_data]
                set_vals  = [post_data[f] for f in fields if f in post_data]

                if set_parts:
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"UPDATE cbr_entry SET {', '.join(set_parts)} "
                            f"WHERE id = %s AND tenant_id = %s",
                            set_vals + [cbr_id, tenant_id]
                        )

                if str(post_data.get('unitedit', 'true')) == 'false':
                    if post_data.get('allocate_type') == 'full' and post_data.get('type') == 'inhouse':
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "SELECT month, order_qty, approx_sam FROM cbr_entry "
                                "WHERE id = %s AND tenant_id = %s",
                                [cbr_id, tenant_id]
                            )
                            row = cursor.fetchone()
                            if row:
                                month, order_qty, approx_sam = row
                                order_booking_min = (order_qty or 0) * (approx_sam or 0)

                                cursor.execute(
                                    "SELECT COUNT(*) FROM tr_capacity_entry "
                                    "WHERE month = %s AND cmp_id = %s AND tenant_id = %s",
                                    [month, cmp_id, tenant_id]
                                )
                                cnt = cursor.fetchone()[0]

                                if cnt > 0:
                                    cursor.execute(
                                        "UPDATE tr_capacity_entry "
                                        "SET allotted_pcs = allotted_pcs + %s, booked_mins = booked_mins + %s "
                                        "WHERE month = %s AND cmp_id = %s AND tenant_id = %s",
                                        [order_qty, order_booking_min, month, cmp_id, tenant_id]
                                    )
                                else:
                                    cursor.execute(
                                        "INSERT INTO tr_capacity_entry "
                                        "(month, cmp_id, allotted_pcs, booked_mins, working_days, "
                                        "per_day_working_hrs, tenant_id, created_time, updated_time) "
                                        "VALUES (%s, %s, %s, %s, 26, 480, %s, NOW(), NOW())",
                                        [month, cmp_id, order_qty, order_booking_min, tenant_id]
                                    )

                                cursor.execute(
                                    "INSERT INTO tr_cbr_po_unit_det "
                                    "(month, cbr_id, cmp_id, booked_qty, booked_mins, tenant_id, created_time, updated_time) "
                                    "VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())",
                                    [month, cbr_id, cmp_id, order_qty, order_booking_min, tenant_id]
                                )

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
    if not month or not emblish_mas_id:
        return

    try:
        entry = MesEmblishCapacityEntry.objects.get(month=month, tenant_id=tenant_id)
    except MesEmblishCapacityEntry.DoesNotExist:
        return

    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE emblish_capacity_entry_det
            SET allotted_capacity = allotted_capacity + %s,
                bal_capacity      = month_capacity - (allotted_capacity + %s),
                updated_time      = NOW()
            WHERE capacity_entry_id = %s
              AND emblish_mas_id    = %s
              AND tenant_id         = %s
        """, [order_tot_qty, order_tot_qty, entry.id, emblish_mas_id, tenant_id])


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
            now              = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')

            # ✅ Helper — converts '' / None / 'null' → None for date fields
            def clean_date(val):
                if not val or str(val).strip() in ('', 'null', 'None', '0000-00-00'):
                    return None
                return val

            # ✅ Helper — converts '' / None to None for int FK fields  
            def clean_int(val, default=0):
                try:
                    return int(val) if val not in ('', None, 'null') else default
                except (ValueError, TypeError):
                    return default

            with connection.cursor() as cursor:

                # ── Save PO Items ──────────────────────────────────────────
                for item in po_items:
                    item_id = item.get('id')

                    # ✅ Clean all date and int fields from item
                    buyer_ord_no   = item.get('buyer_ord_no',   '')
                    buyer_ord_dt   = '2025-12-01'
                    buyer_ex_fac_dt= '2025-12-01'
                    po_no          = item.get('po_no',          '')
                    po_ex_fac_dt   = clean_date(item.get('po_ex_fac_dt')   or item.get('delivery_date'))
                    buyer_name     = item.get('buyer_name',     '')
                    buyer_id       = clean_int(item.get('buyer_id'))
                    style_no       = item.get('style_no',       '')
                    style_id       = clean_int(item.get('style_id'))
                    style_type     = item.get('style_type',     '')
                    total_ord_qty  = clean_int(item.get('total_ord_qty') or item.get('qty'))

                    if item_id:
                        cursor.execute("""
                            UPDATE cbr_po_details SET
                                buyer_ord_no=%s, buyer_ord_dt=%s, buyer_ex_fac_dt=%s,
                                po_no=%s, po_ex_fac_dt=%s, buyer_name=%s, buyer_id=%s,
                                style_no=%s, style_id=%s, style_type=%s,
                                total_ord_qty=%s, updated_time=%s, updated_by=%s
                            WHERE id=%s AND tenant_id=%s
                        """, [
                            buyer_ord_no, buyer_ord_dt, buyer_ex_fac_dt,
                            po_no, po_ex_fac_dt, buyer_name, buyer_id,
                            style_no, style_id, style_type,
                            total_ord_qty, now, user,
                            item_id, tenant_id
                        ])
                        po_id = item_id
                    else:
                        cursor.execute("""
                            INSERT INTO cbr_po_details (
                                cbr_id, buyer_ord_no, buyer_ord_dt, buyer_ex_fac_dt,
                                po_no, po_ex_fac_dt, buyer_name, buyer_id,
                                style_no, style_id, style_type, total_ord_qty,
                                tenant_id, created_time, updated_time, created_by, updated_by
                            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """, [
                            cbr_id,
                            buyer_ord_no, buyer_ord_dt, buyer_ex_fac_dt,
                            po_no, po_ex_fac_dt, buyer_name, buyer_id,
                            style_no, style_id, style_type, total_ord_qty,
                            tenant_id, now, now, user, user
                        ])
                        po_id = cursor.lastrowid

                    # ── Save Colors ────────────────────────────────────────
                    for color in item.get('colors', []):
                        clr_id = color.get('id')

                        color_id    = clean_int(color.get('color_id'))
                        qty         = clean_int(color.get('qty'))
                        cut_ord_qty = clean_int(color.get('cut_ord_qty'))

                        if clr_id:
                            cursor.execute("""
                                UPDATE cbr_po_clrwise SET
                                    color_id=%s, qty=%s, cut_ord_qty=%s,
                                    updated_time=%s, updated_by=%s
                                WHERE id=%s AND tenant_id=%s
                            """, [color_id, qty, cut_ord_qty, now, user, clr_id, tenant_id])
                            po_clrwise_id = clr_id
                        else:
                            cursor.execute("""
                                INSERT INTO cbr_po_clrwise (
                                    po_id, color_id, qty, cut_ord_qty,
                                    tenant_id, created_time, updated_time, created_by, updated_by
                                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                            """, [po_id, color_id, qty, cut_ord_qty, tenant_id, now, now, user, user])
                            po_clrwise_id = cursor.lastrowid

                        # ── Save Sizes ─────────────────────────────────────
                        for size in color.get('sizes', []):
                            size_id     = size.get('id')
                            s_size_id   = clean_int(size.get('size_id'))
                            s_qty       = clean_int(size.get('qty'))
                            s_cut_qty   = clean_int(size.get('cut_ord_qty'))

                            if size_id:
                                cursor.execute("""
                                    UPDATE cbr_po_sizewise SET
                                        size_id=%s, qty=%s, cut_ord_qty=%s,
                                        updated_time=%s, updated_by=%s
                                    WHERE id=%s AND tenant_id=%s
                                """, [s_size_id, s_qty, s_cut_qty, now, user, size_id, tenant_id])
                            else:
                                cursor.execute("""
                                    INSERT INTO cbr_po_sizewise (
                                        po_id, po_clrwise_id, color_id, size_id,
                                        qty, cut_ord_qty,
                                        tenant_id, created_time, updated_time, created_by, updated_by
                                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                                """, [
                                    po_id, po_clrwise_id, color_id,
                                    s_size_id, s_qty, s_cut_qty,
                                    tenant_id, now, now, user, user
                                ])

                        # ── Delete removed sizes ───────────────────────────
                        for rs in color.get('removed_sizes', []):
                            cursor.execute(
                                "DELETE FROM cbr_po_sizewise WHERE id=%s AND tenant_id=%s",
                                [rs, tenant_id]
                            )

                    # ── Delete removed colors (+ their sizes) ──────────────
                    for crs in item.get('removed_colors', []):
                        cursor.execute(
                            "DELETE FROM cbr_po_sizewise WHERE po_clrwise_id=%s AND tenant_id=%s",
                            [crs, tenant_id]
                        )
                        cursor.execute(
                            "DELETE FROM cbr_po_clrwise WHERE id=%s AND tenant_id=%s",
                            [crs, tenant_id]
                        )

                # ── Delete removed PO items ────────────────────────────────
                for ri in removed_po_items:
                    cursor.execute(
                        "DELETE FROM cbr_po_sizewise WHERE po_id=%s AND tenant_id=%s",
                        [ri, tenant_id]
                    )
                    cursor.execute(
                        "DELETE FROM cbr_po_clrwise WHERE po_id=%s AND tenant_id=%s",
                        [ri, tenant_id]
                    )
                    cursor.execute(
                        "DELETE FROM cbr_po_details WHERE id=%s AND tenant_id=%s",
                        [ri, tenant_id]
                    )

                # ── Update PO qty on CBR ───────────────────────────────────
                cursor.execute(
                    "UPDATE cbr_entry SET po_qty=%s WHERE id=%s AND tenant_id=%s",
                    [po_qty, cbr_id, tenant_id]
                )

            return api_response('true', 0, 'success', 'PO Entry Saved', '', '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


class GetPOEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            with connection.cursor() as cursor:

                # ── CBR Header ─────────────────────────────────────────
                cursor.execute("""
                    SELECT
                        ce.id, ce.cbr_no, ce.mm_id, ce.merchant_id, ce.ord_rec_date,
                        ce.buyer_id, ce.buyer_dept_id, ce.month, ce.style_id,
                        ce.style_type_id, ce.desc, ce.season_id, ce.fabric_type_id,
                        ce.emplishment_id,  ce.currency_id,
                        ce.order_qty, ce.price, ce.order_value, ce.po_qty,
                        ce.buyer_style_id,
                        ex_factory_date,
                        mm.name  AS mm_name,
                        b.name   AS buyer,
                        bs.name  AS buyer_style_no,
                        mer.name AS merchant,
                        st.name  AS style,
                        cur.name AS currency
                    FROM cbr_entry ce
                    LEFT JOIN marketing_manager_mas mm  ON mm.id  = ce.mm_id
                    LEFT JOIN buyer_mas b               ON b.id   = ce.buyer_id
                    LEFT JOIN buyer_style_no bs        ON bs.id  = ce.buyer_style_id
                    LEFT JOIN merchandiser_mas mer      ON mer.id = ce.merchant_id
                    LEFT JOIN order_style_no st              ON st.id  = ce.style_id
                    LEFT JOIN currency_mas cur          ON cur.id = ce.currency_id
                    WHERE ce.id = %s AND ce.tenant_id = %s
                """, [cbr_id, tenant_id])

                row = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'CBR not found', '', '')

                cols = [col[0] for col in cursor.description]
                data = dict(zip(cols, row))
                data['display_cbr_no'] = f"{data.get('style', '')} / {data.get('cbr_no', '')}"

                # ── PO Items ───────────────────────────────────────────
                cursor.execute("""
                    SELECT * FROM cbr_po_details
                    WHERE cbr_id = %s AND tenant_id = %s
                """, [cbr_id, tenant_id])

                po_cols  = [col[0] for col in cursor.description]
                po_items = [dict(zip(po_cols, r)) for r in cursor.fetchall()]

                for item in po_items:
                    po_id = item['id']

                    # Colors
                    cursor.execute("""
                        SELECT * FROM cbr_po_clrwise
                        WHERE po_id = %s AND tenant_id = %s
                    """, [po_id, tenant_id])
                    clr_cols = [col[0] for col in cursor.description]
                    colors   = [dict(zip(clr_cols, r)) for r in cursor.fetchall()]

                    for color in colors:
                        # Sizes
                        cursor.execute("""
                            SELECT ps.*, sm.name AS size_name
                            FROM cbr_po_sizewise ps
                            LEFT JOIN size_mas sm ON sm.id = ps.size_id
                            WHERE ps.po_id = %s AND ps.po_clrwise_id = %s
                            AND ps.tenant_id = %s
                        """, [po_id, color['id'], tenant_id])

                        sz_cols = [col[0] for col in cursor.description]
                        sizes   = [dict(zip(sz_cols, r)) for r in cursor.fetchall()]

                        for s in sizes:
                            s['qty'] = float(s['qty'])

                        color['sizes']         = sizes
                        color['removed_sizes'] = []

                    item['colors']         = colors
                    item['removed_colors'] = []

                data['po_items']         = po_items
                data['removed_po_items'] = []

            return api_response('false', 0, '', '', data, data)
            

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


class GetPOSizesAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, size_group_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT sizes as size_id FROM size_group_mas
                    WHERE id = %s AND tenant_id = %s
                """, [size_group_id, tenant_id])

                row = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'Size group not found', '', '')

                size_ids = [s.strip() for s in row[0].split(',') if s.strip()]
                data     = []

                for sid in size_ids:
                    cursor.execute("""
                        SELECT id AS value, name FROM size_mas WHERE id = %s
                    """, [sid])
                    sm = cursor.fetchone()
                    if sm:
                        data.append({'value': sm[0], 'name': sm[1]})

            return api_response('false', 0, '', '', data,'' )

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')