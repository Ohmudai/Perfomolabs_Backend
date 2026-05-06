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

import json


# =====================================================
# 1. ORDER ENTRY SAVE (CREATE / UPDATE)
# Equivalent: addCbrEntry()
# =====================================================
class OrderEntrySaveAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data    = json.loads(request.data.get('value')) if request.data.get('value') else request.data
            save_id = data.get('id') or None

            # ── UPDATE ────────────────────────────────────────────────────
            if save_id:
                try:
                    instance = CbrEntry.objects.get(id=save_id)
                except CbrEntry.DoesNotExist:
                    return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

                # Handle image
                cbr_img_url = data.get('cbr_img_url', '')
                if cbr_img_url:
                    img_data = _save_cbr_image('cbr_entry', data.get('cbr_no'), cbr_img_url)
                    data['cbr_img_url'] = img_data.get('url') or cbr_img_url

                # Reset plan_revised if revised_ex_factory_date changed
                if str(instance.revised_ex_factory_date) != str(data.get('revised_ex_factory_date', '')):
                    data['plan_revised'] = 0

                    data['created_by'] = 1
                    data['updated_by'] = 1
                    data['session_id'] = 1

                serializer = CbrEntrySerializer(instance, data=data, partial=True)
                if not serializer.is_valid():
                    return api_response('false', 1, 'error', 'Validation failed', serializer.errors, '')

                cbr_entry = serializer.save(updated_time=timezone.now())

                # ── Capacity update (full + inhouse only) ─────────────────
                if data.get('allocate_type') == 'full' and data.get('type') == 'inhouse':
                    month        = data.get('month')
                    pre_month    = data.get('pre_month')
                    cmp_id       = data.get('cmp_id')
                    order_qty    = int(data.get('order_qty', 0))
                    pre_order_qty = int(data.get('pre_order_qty', 0))

                    if month != pre_month or order_qty != pre_order_qty:
                        if month != pre_month:
                            # Subtract from old month
                            CapacityEntry.objects.filter(month=pre_month, cmp_id=cmp_id).update(
                                allotted_pcs=connection.ops.combine_expression(
                                    'allotted_pcs', '-', pre_order_qty
                                )
                            )
                            # Use raw query to match PHP exactly
                            with connection.cursor() as cursor:
                                cursor.execute(
                                    "UPDATE tr_capacity_entry SET allotted_pcs = allotted_pcs - %s WHERE month = %s AND cmp_id = %s",
                                    [pre_order_qty, pre_month, cmp_id]
                                )
                                cursor.execute(
                                    "SELECT COUNT(*) FROM tr_capacity_entry WHERE month = %s AND cmp_id = %s",
                                    [month, cmp_id]
                                )
                                cnt = cursor.fetchone()[0]

                                if cnt > 0:
                                    cursor.execute(
                                        "UPDATE tr_capacity_entry SET allotted_pcs = allotted_pcs + %s WHERE month = %s AND cmp_id = %s",
                                        [order_qty, month, cmp_id]
                                    )
                                else:
                                    cursor.execute(
                                        "INSERT INTO tr_capacity_entry (month, cmp_id, allotted_pcs, working_days, created_time, updated_time) VALUES (%s, %s, %s, 26, NOW(), NOW())",
                                        [month, cmp_id, order_qty]
                                    )
                        else:
                            # Same month, qty changed
                            diff = order_qty - pre_order_qty
                            with connection.cursor() as cursor:
                                cursor.execute(
                                    "UPDATE tr_capacity_entry SET allotted_pcs = allotted_pcs + %s WHERE month = %s AND cmp_id = %s",
                                    [diff, month, cmp_id]
                                )

                # ── Embellishment details ──────────────────────────────────
                emblish_list = data.get('emblish_list', [])
                for item in emblish_list:
                    item['cbr_entry'] = cbr_entry.id
                    item['created_by'] = 1
                    item['updated_by'] = 1
                    item['session_id'] = 1
                    item_id = item.get('id') or None

                    if item_id:
                        try:
                            emb_instance = CbrEntryEmblishDet.objects.get(id=item_id)
                            emb_ser = CbrEntryEmblishDetSerializer(emb_instance, data=item, partial=True)
                        except CbrEntryEmblishDet.DoesNotExist:
                            emb_ser = CbrEntryEmblishDetSerializer(data=item)
                    else:
                        emb_ser = CbrEntryEmblishDetSerializer(data=item)

                    if not emb_ser.is_valid():
                        return api_response('false', 1, 'error', 'Embellishment validation failed', emb_ser.errors, '')

                    emb_ser.save()

                    # Update allotted capacity
                    pre_qty    = int(item.get('pre_order_tot_qty', 0))
                    order_qty  = int(item.get('order_tot_qty', 0))
                    diff_qty   = order_qty - pre_qty
                    _add_allotted_capacity(data.get('month'), item.get('emblish_mas_id'), diff_qty)

                return api_response('true', 0, 'success', 'CBR ENTRY Updated!', '', '')

            # ── CREATE ────────────────────────────────────────────────────
            else:
                # Check style_id duplicate
                if CbrEntry.objects.filter(style_id=data.get('style_id')).exists():
                    return api_response('true', 1, 'error', 'Style No Already Exists In Order Entry!', '', '')

                # Auto-generate cbr_no
                max_cbr = CbrEntry.objects.aggregate(max_no=Max('cbr_no'))['max_no'] or 0
                data['cbr_no'] = max_cbr + 1

                # Handle image
                cbr_img_url = data.get('cbr_img_url', '')
                if cbr_img_url:
                    img_data = _save_cbr_image('cbr_entry', data['cbr_no'], cbr_img_url)
                    data['cbr_img_url'] = img_data.get('url') or cbr_img_url

                serializer = CbrEntrySerializer(data=data)
                if not serializer.is_valid():
                    return api_response('false', 1, 'error', 'Validation failed', serializer.errors, '')

                cbr_entry = serializer.save()

                # ── Embellishment details ──────────────────────────────────
                emblish_list = data.get('emblish_list', [])
                for item in emblish_list:
                    item['cbr_entry'] = cbr_entry.id
                    item['created_by'] = 1
                    item['updated_by'] = 1
                    item['session_id'] = 1
                    emb_ser = CbrEntryEmblishDetSerializer(data=item)
                    if not emb_ser.is_valid():
                        return api_response('false', 1, 'error', 'Embellishment validation failed', emb_ser.errors, '')
                    emb_ser.save()
                    _add_allotted_capacity(data.get('month'), item.get('emblish_mas_id'), item.get('order_tot_qty', 0))

                return api_response('true', 0, 'success', 'CBR ENTRY Saved!', data['cbr_no'], '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 2. ORDER ENTRY LIST (paginated)
# =====================================================
class OrderEntryListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            try:
                page      = int(request.data.get('page', 1))
                page_size = int(request.data.get('page_size', 10))
            except (ValueError, TypeError):
                page, page_size = 1, 10

            offset = (page - 1) * page_size

            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM cbr_entry")
                total_count = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT
                        ce.*,
                        s.name as style_no,
                        b.name  AS buyer_name,
                        mm.name AS mm_name,
                        m.name  AS merchant_name,
                        se.name AS season_name,
                        cu.name AS currency_code
                    FROM cbr_entry ce
                    LEFT JOIN order_style_no s  ON s.id  = ce.style_id
                    LEFT JOIN buyer_mas b           ON b.id  = ce.buyer_id
                    LEFT JOIN marketing_manager_mas mm ON mm.id = ce.mm_id
                    LEFT JOIN merchandiser_mas m    ON m.id  = ce.merchant_id
                    LEFT JOIN season se         ON se.id = ce.season_id
                    LEFT JOIN currency_mas cu       ON cu.id = ce.currency_id
                    ORDER BY ce.id DESC
                    LIMIT %s OFFSET %s
                """, [page_size, offset])

                columns = [col[0] for col in cursor.description]
                rows    = [dict(zip(columns, row)) for row in cursor.fetchall()]

            for row in rows:
                for key, val in row.items():
                    if hasattr(val, 'isoformat'):
                        row[key] = str(val)

            return api_response(
                'true', 0, 'success',
                'Order Entries fetched successfully',
                {'data': rows, 'rowCount': total_count},
                {
                    'total':       total_count,
                    'page':        page,
                    'page_size':   page_size,
                    'total_pages': (total_count + page_size - 1) // page_size,
                }
            )

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 3. ORDER ENTRY DETAIL (edit-load)
# =====================================================
class OrderEntryDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        try:
            with connection.cursor() as cursor:
                # Header
                cursor.execute("""
                    SELECT
                        ce.*,
                        s.name as style_no,
                        b.name  AS buyer_name,
                        mm.name AS mm_name,
                        m.name  AS merchant_name,
                        se.name AS season_name,
                        cu.name AS currency_code
                    FROM cbr_entry ce
                    LEFT JOIN order_style_no s     ON s.id  = ce.style_id
                    LEFT JOIN buyer_mas b              ON b.id  = ce.buyer_id
                    LEFT JOIN marketing_manager_mas mm ON mm.id = ce.mm_id
                    LEFT JOIN merchandiser_mas m       ON m.id  = ce.merchant_id
                    LEFT JOIN season se            ON se.id = ce.season_id
                    LEFT JOIN currency_mas cu          ON cu.id = ce.currency_id
                    WHERE ce.id = %s
                """, [pk])

                cols = [c[0] for c in cursor.description]
                row  = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'Order Entry not found', '', '')

                data = dict(zip(cols, row))
                for k, v in data.items():
                    if hasattr(v, 'isoformat'):
                        data[k] = str(v)

                # Embellishment detail lines
                cursor.execute("""
                    SELECT
                        ed.*,
                        em.name,
                        um.name AS uom
                    FROM cbr_entry_emblish_det ed
                    LEFT JOIN embellishment_mas em ON em.id = ed.emblish_mas_id
                    LEFT JOIN uom_mas um           ON um.id = em.uom_id
                    WHERE ed.cbr_entry_id = %s
                """, [pk])
                det_cols = [c[0] for c in cursor.description]
                data['emblish_list'] = [dict(zip(det_cols, r)) for r in cursor.fetchall()]

            return api_response('true', 0, 'success', 'Order Entry fetched', data, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 4. ORDER ENTRY DELETE
# =====================================================
class OrderEntryDeleteAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk):
        try:
            try:
                instance = CbrEntry.objects.get(pk=pk)
            except CbrEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Order Entry not found', '', '')

            instance.delete()  # CASCADE deletes emblish_details too
            return api_response('true', 0, 'success', 'Order Entry deleted successfully', '', '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# HELPERS
# =====================================================

def _save_cbr_image(folder, cbr_no, img_url):
    """
    TODO: implement actual image saving logic.
    Mirror of PHP: $this->files->SaveCbrImages()
    Return dict: { "url": "...", "img_name": "..." }
    """
    return {"url": img_url, "img_name": ""}


def _add_allotted_capacity(month, emblish_mas_id, order_tot_qty):
    """
    Mirror of PHP: $this->emblish_capacity_entry_det->addAllottedCapacity()
    Finds the capacity entry for the given month and updates allotted_capacity
    on the matching detail line.
    """
    if not month or not emblish_mas_id:
        return

    try:
        entry = MesEmblishCapacityEntry.objects.get(month=month)
    except MesEmblishCapacityEntry.DoesNotExist:
        return  # no capacity entry for this month — skip

    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE emblish_capacity_entry_det
            SET allotted_capacity = allotted_capacity + %s,
                bal_capacity      = month_capacity - (allotted_capacity + %s),
                updated_time      = NOW()
            WHERE capacity_entry_id = %s
              AND emblish_mas_id    = %s
        """, [order_tot_qty, order_tot_qty, entry.id, emblish_mas_id])


class UnitCapacityDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
 
    def post(self, request, pk, cmp_id):
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT month, order_qty FROM cbr_entry WHERE id = %s",
                    [pk]
                )
                row = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'CBR Entry not found', '', '')
                month, cbr_qty = row
 
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT IFNULL(planned_pcs, 0), IFNULL(allotted_pcs, 0) "
                    "FROM tr_capacity_entry WHERE month = %s AND cmp_id = %s",
                    [month, cmp_id]
                )
                cap_row = cursor.fetchone()
 
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM cbr_entry WHERE id = %s AND cmp_id = %s",
                    [pk, cmp_id]
                )
                unit_allocation = cursor.fetchone()[0]
 
            cbr_qty    = cbr_qty or 0
            act_plan   = cap_row[0] if cap_row else 0
            planned_qty = round(act_plan * 10 / 100) + act_plan   # 110% of plan
 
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
# 10. DELETE CBR ENTRY
# Equivalent: DeleteCbrEntry($id)
# =====================================================
class OrderEntryDeleteAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
 
    def delete(self, request, pk):
        try:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM cbr_entry WHERE id = %s", [pk])
                cursor.execute("DELETE FROM tr_po_entry WHERE cbr_id = %s", [pk])
                cursor.execute("DELETE FROM tr_po_clrwise WHERE cbr_id = %s", [pk])
                cursor.execute("DELETE FROM tr_po_sizewise WHERE cbr_id = %s", [pk])
 
            return api_response('true', 0, 'success', 'Cbr Entry Deleted Successfully', '', '')
 
        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')
 
 
# =====================================================
# HELPERS
# =====================================================
 
def _save_cbr_image(folder, cbr_no, img_url):
    """
    TODO: implement actual image saving logic.
    Mirror of PHP: $this->files->SaveCbrImages()
    Return dict: { "url": "...", "img_name": "..." }
    """
    return {"url": img_url, "img_name": ""}
 
 
def _add_allotted_capacity(month, emblish_mas_id, order_tot_qty):
    """
    Mirror of PHP: $this->emblish_capacity_entry_det->addAllottedCapacity()
    """
    if not month or not emblish_mas_id:
        return
 
    try:
        entry = MesEmblishCapacityEntry.objects.get(month=month)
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
        """, [order_tot_qty, order_tot_qty, entry.id, emblish_mas_id])

class UpdateUnitAllocationAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
 
    @transaction.atomic
    def post(self, request):
        try:
            post_data = request.data
            cbr_id    = post_data.get('id')
            cmp_id    = post_data.get('cmp_id')
 
            if str(post_data.get('unallocate', 'false')) == 'true':
                # Unallocate: reverse capacity if full + inhouse
                if post_data.get('allocate_type') == 'full' and post_data.get('type') == 'inhouse':
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT month, order_qty, approx_sam FROM cbr_entry WHERE id = %s", [cbr_id])
                        row = cursor.fetchone()
                        if row:
                            month, order_qty, approx_sam = row
                            order_booking_min = (order_qty or 0) * (approx_sam or 0)
 
                            cursor.execute(
                                "DELETE FROM tr_cbr_po_unit_det WHERE cbr_id = %s",
                                [cbr_id]
                            )
                            cursor.execute(
                                "UPDATE tr_capacity_entry SET allotted_pcs = allotted_pcs - %s, "
                                "booked_mins = booked_mins - %s "
                                "WHERE month = %s AND cmp_id = %s",
                                [order_qty, order_booking_min, month, cmp_id]
                            )
 
                # Reset allocation fields
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE cbr_entry SET cmp_id = 0, party_id = 0, allocate_type = '', type = '' WHERE id = %s",
                        [cbr_id]
                    )
 
            else:
                # Save allocation
                fields = ['allocate_type', 'type', 'cmp_id', 'party_id']
                set_parts = [f"{f} = %s" for f in fields if f in post_data]
                set_vals  = [post_data[f] for f in fields if f in post_data]
 
                if set_parts:
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"UPDATE cbr_entry SET {', '.join(set_parts)} WHERE id = %s",
                            set_vals + [cbr_id]
                        )
 
                if str(post_data.get('unitedit', 'true')) == 'false':
                    if post_data.get('allocate_type') == 'full' and post_data.get('type') == 'inhouse':
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "SELECT month, order_qty, approx_sam FROM cbr_entry WHERE id = %s",
                                [cbr_id]
                            )
                            row = cursor.fetchone()
                            if row:
                                month, order_qty, approx_sam = row
                                order_booking_min = (order_qty or 0) * (approx_sam or 0)
 
                                cursor.execute(
                                    "SELECT COUNT(*) FROM tr_capacity_entry WHERE month = %s AND cmp_id = %s",
                                    [month, cmp_id]
                                )
                                cnt = cursor.fetchone()[0]
 
                                if cnt > 0:
                                    cursor.execute(
                                        "UPDATE tr_capacity_entry SET allotted_pcs = allotted_pcs + %s, "
                                        "booked_mins = booked_mins + %s "
                                        "WHERE month = %s AND cmp_id = %s",
                                        [order_qty, order_booking_min, month, cmp_id]
                                    )
                                else:
                                    cursor.execute(
                                        "INSERT INTO tr_capacity_entry "
                                        "(month, cmp_id, allotted_pcs, booked_mins, working_days, per_day_working_hrs, created_time, updated_time) "
                                        "VALUES (%s, %s, %s, %s, 26, 480, NOW(), NOW())",
                                        [month, cmp_id, order_qty, order_booking_min]
                                    )
 
                                cursor.execute(
                                    "INSERT INTO tr_cbr_po_unit_det "
                                    "(month, cbr_id, cmp_id, booked_qty, booked_mins, created_time, updated_time) "
                                    "VALUES (%s, %s, %s, %s, %s, NOW(), NOW())",
                                    [month, cbr_id, cmp_id, order_qty, order_booking_min]
                                )
 
            return api_response('true', 0, 'success', 'Unit Allocation Updated!', '', '')
 
        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')