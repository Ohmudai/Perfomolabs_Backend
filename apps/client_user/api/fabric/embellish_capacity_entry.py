from django.db import connection, transaction
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry
from apps.client_user.models.fabric.emblish_capacity_entry_det import MesEmblishCapacityEntryDet
from core.services.api_response import api_response
from django.http import JsonResponse

import json


# =====================================================
# 1. GET EMBELLISHMENT MASTER LIST
# Equivalent: getEmblishMasterList()
# =====================================================
class GetEmblishMasterListAPI(APIView):
    """
    GET — returns all active embellishment master records with UOM name
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        em.id          AS emblish_mas_id,
                        em.name,
                        em.uom_id,
                        um.name        AS uom
                    FROM embellishment_mas em
                    LEFT JOIN uom_mas um ON um.id = em.uom_id
                    WHERE em.status = 1
                """)
                cols = [c[0] for c in cursor.description]
                data = [dict(zip(cols, row)) for row in cursor.fetchall()]

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 2. ADD / UPDATE EMBELLISHMENT CAPACITY ENTRY
# Equivalent: addEmblishCapacityEntry()
# =====================================================
class AddEmblishCapacityEntryAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data         = json.loads(request.data.get('value'))
            emblish_list = data.get('emblish_list', [])
            save_id      = data.get('id') or None

            with connection.cursor() as cursor:

                if save_id:
                    # ── Update existing header ──────────────────────────
                    cursor.execute("""
                        UPDATE emblish_capacity_entry
                        SET working_days = %s,
                            month        = %s,
                            updated_time   = NOW()
                        WHERE id = %s
                    """, [
                        data.get('working_days'),
                        data.get('month'),
                        save_id
                    ])
                    capacity_entry_id = save_id

                else:
                    # ── Insert new header ───────────────────────────────
                    cursor.execute("""
                        INSERT INTO emblish_capacity_entry (
                            working_days, month,
                            created_time, updated_time
                        )
                        VALUES (%s, %s, NOW(), NOW())
                    """, [
                        data.get('working_days'),
                        data.get('month')
                    ])
                    capacity_entry_id = cursor.lastrowid

                # ── Detail lines ────────────────────────────────────────
                for line in emblish_list:
                    line_id = line.get('id') or None

                    if line_id:
                        # Update existing detail line
                        cursor.execute("""
                            UPDATE emblish_capacity_entry_det
                            SET emblish_mas_id = %s,                              
                                pd_capacity    = %s,
                                month_capacity = %s,
                                updated_time     = NOW()
                            WHERE id = %s
                        """, [
                            line.get('emblish_mas_id'),                          
                            line.get('pd_capacity',    0),
                            line.get('month_capacity', 0),
                            line_id
                        ])

                    else:
                        # Insert new detail line
                        cursor.execute("""
                            INSERT INTO emblish_capacity_entry_det (
                                capacity_entry_id, emblish_mas_id,
                                 pd_capacity, month_capacity,
                                created_time, updated_time
                            )
                            VALUES (%s, %s, %s, %s, NOW(), NOW())
                        """, [
                            capacity_entry_id,
                            line.get('emblish_mas_id'),                       
                            line.get('pd_capacity',    0),
                            line.get('month_capacity', 0)
                        ])

            msg = 'Emblishment Capacity Updated' if save_id else 'Emblishment Capacity Saved'
            return JsonResponse({'status': 'success', 'id': capacity_entry_id, 'message': msg})

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return JsonResponse({'status': 'error', 'message': str(e)})

# =====================================================
# 3. LIST EMBELLISHMENT CAPACITY ENTRIES (paginated)
# Equivalent: listEmblishCapacityEntry()
# =====================================================
class ListEmblishCapacityEntryAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            # pagination params
            try:
                page      = int(request.data.get('page', 1))
                page_size = int(request.data.get('page_size', 10))
            except (ValueError, TypeError):
                page, page_size = 1, 10

            offset = (page - 1) * page_size

            # optional filter
            month        = request.data.get('month')
            where_clause = ""
            params       = []

            if month and month not in ('', 'null'):
                where_clause = "WHERE month = %s"
                params       = [month]

            with connection.cursor() as cursor:

                # total count
                cursor.execute(
                    f"SELECT COUNT(*) FROM emblish_capacity_entry {where_clause}",
                    params
                )
                total_count = cursor.fetchone()[0]

                # paginated data
                cursor.execute(
                    f"""
                    SELECT *
                    FROM emblish_capacity_entry
                    {where_clause}
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                    """,
                    params + [page_size, offset]
                )
                columns = [col[0] for col in cursor.description]
                rows    = [dict(zip(columns, row)) for row in cursor.fetchall()]

            # serialize date/datetime fields
            for row in rows:
                for key, val in row.items():
                    if hasattr(val, 'isoformat'):
                        row[key] = str(val)

            return api_response(
                'true', 0, 'success',
                'Embellishment Capacity fetched successfully',
                {
                    'data':     rows,
                    'rowCount': total_count,
                },
                {
                    'total':       total_count,
                    'page':        page,
                    'page_size':   page_size,
                    'total_pages': (total_count + page_size - 1) // page_size,
                }
            )

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 4. GET EMBELLISHMENT CAPACITY ENTRY (edit-load)
# Equivalent: getEmblishCapacityEntry($id)
# =====================================================
class GetEmblishCapacityEntryAPI(APIView):
    """
    GET — load header + all detail lines (left-joined against master list)
    Used for edit/form-load
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        try:
            with connection.cursor() as cursor:
                # Header
                cursor.execute("SELECT * FROM emblish_capacity_entry WHERE id = %s", [pk])
                cols = [c[0] for c in cursor.description]
                row  = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'Entry not found', '', '')
                data = dict(zip(cols, row))
                for k, v in data.items():
                    if hasattr(v, 'isoformat'):
                        data[k] = str(v)

                # Detail lines — left-join so every master row appears
                cursor.execute("""
                    SELECT
                        em.id          AS emblish_mas_id,
                        x.id,
                        x.capacity_entry_id,
                        COALESCE(x.pd_capacity,       0) AS pd_capacity,
                        COALESCE(x.month_capacity,    0) AS month_capacity,
                        COALESCE(x.allotted_capacity, 0) AS allotted_capacity,
                        COALESCE(x.bal_capacity,      0) AS bal_capacity,
                        em.name,
                        um.name AS uom
                    FROM embellishment_mas em
                    LEFT JOIN (
                        SELECT * FROM emblish_capacity_entry_det
                        WHERE capacity_entry_id = %s
                    ) x ON em.id = x.emblish_mas_id
                    LEFT JOIN uom_mas um ON um.id = em.uom_id
                    WHERE em.status = 1
                """, [pk])
                det_cols = [c[0] for c in cursor.description]
                data['emblish_list'] = [
                    dict(zip(det_cols, r)) for r in cursor.fetchall()
                ]

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 5. GET EMBELLISHMENT CAPACITY VIEW (read-only)
# Equivalent: getEmplishCapacityView($id)
# =====================================================
class GetEmblishCapacityViewAPI(APIView):
    """
    GET — load header + only saved detail lines (no left-join against master)
    Used for view/display mode
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        try:
            with connection.cursor() as cursor:
                # Header
                cursor.execute("SELECT * FROM emblish_capacity_entry WHERE id = %s", [pk])
                cols = [c[0] for c in cursor.description]
                row  = cursor.fetchone()
                if not row:
                    return api_response('false', 1, 'error', 'Entry not found', '', '')
                data = dict(zip(cols, row))
                for k, v in data.items():
                    if hasattr(v, 'isoformat'):
                        data[k] = str(v)

                # Only saved detail lines (inner join behaviour — no nulls)
                cursor.execute("""
                    SELECT
                        d.*,
                        em.name,
                        um.name AS uom
                    FROM emblish_capacity_entry_det d
                    LEFT JOIN embellishment_mas em ON em.id = d.emblish_mas_id
                    LEFT JOIN uom_mas um         ON um.id = em.uom_id
                    WHERE d.capacity_entry_id = %s
                """, [pk])
                det_cols = [c[0] for c in cursor.description]
                data['emblish_list'] = [
                    dict(zip(det_cols, r)) for r in cursor.fetchall()
                ]

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 6. GET EMBELLISHMENT CAPACITY DETAIL (for order/planning)
# Equivalent: getEmblishCapactityDet()
# =====================================================
class GetEmblishCapacityDetAPI(APIView):
    """
    POST — fetch planned qty + pre-allotted qty for given embellishment IDs & month
    Body: { emplishment_id: "1,2,3" or [1,2,3], month: "2026-02-01" }
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            emplishment_ids_raw = request.data.get('emplishment_id', '')
            month               = request.data.get('month', '')

            # Handle both array [1, 2] and string "1,2"
            try:
                if isinstance(emplishment_ids_raw, list):
                    id_list = [int(i) for i in emplishment_ids_raw]
                else:
                    id_list = [int(i.strip()) for i in str(emplishment_ids_raw).split(',') if i.strip()]
            except ValueError:
                return api_response('false', 1, 'error', 'Invalid emplishment_id', '', '')

            if not id_list or not month:
                return api_response('false', 1, 'error', 'emplishment_id and month are required', '', '')

            placeholders = ','.join(['%s'] * len(id_list))

            with connection.cursor() as cursor:

                # ── Main query (mirrors PHP exactly) ──────────────────────────
                cursor.execute(f"""
                    SELECT
                        d.emblish_mas_id,
                        CASE WHEN d.month_capacity > 0 THEN d.month_capacity ELSE 1 END AS plannedqty,
                        d.allotted_capacity AS pre_allotted_qty
                    FROM emblish_capacity_entry e
                    INNER JOIN emblish_capacity_entry_det d ON e.id = d.capacity_entry_id
                    WHERE e.month = %s
                      AND d.emblish_mas_id IN ({placeholders})
                """, [month] + id_list)

                cols = [c[0] for c in cursor.description]
                data = [dict(zip(cols, row)) for row in cursor.fetchall()]

                # ── Fallback — no entry for this month (mirrors PHP sizeof == 0) ──
                if not data:
                    cursor.execute(f"""
                        SELECT
                            id  AS emblish_mas_id,
                            0   AS plannedqty,
                            0   AS pre_allotted_qty
                        FROM embellishment_mas
                        WHERE id IN ({placeholders})
                    """, id_list)
                    cols = [c[0] for c in cursor.description]
                    data = [dict(zip(cols, row)) for row in cursor.fetchall()]

                # ── Attach name + UOM for each row (mirrors PHP foreach) ───────
                for d in data:
                    cursor.execute("""
                        SELECT em.name, um.name AS uom
                        FROM embellishment_mas em
                        LEFT JOIN uom_mas um ON um.id = em.uom_id
                        WHERE em.id = %s
                    """, [d['emblish_mas_id']])
                    meta = cursor.fetchone()
                    if meta:
                        d['name'] = meta[0] or ''
                        d['uom']  = meta[1] or ''
                    else:
                        d['name'] = ''
                        d['uom']  = ''

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            import traceback; print(traceback.format_exc())
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 7. GET EMBELLISHMENT CAPACITY DATA BY MONTH
# Equivalent: getEmblishCapacityData($month)
# =====================================================
class GetEmblishCapacityDataByMonthAPI(APIView):
    """
    GET — fetch capacity entry header + detail lines for a given month
    Returns null if no entry exists for that month
    URL param: /emblish-capacity/month/<month>/
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, month):
        try:
            try:
                entry = MesEmblishCapacityEntry.objects.only('id', 'month', 'working_days').get(month=month)
            except MesEmblishCapacityEntry.DoesNotExist:
                return api_response('false', 0, '', '', None, '')

            data = {
                'id':           entry.id,
                'month':        str(entry.month),
                'working_days': entry.working_days,
            }

            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        d.*,
                        em.name,
                        um.name AS uom
                    FROM emblish_capacity_entry_det d
                    LEFT JOIN embellishment_mas em ON em.id = d.emblish_mas_id
                    LEFT JOIN uom_mas um         ON um.id = em.uom_id
                    WHERE d.capacity_entry_id = %s
                """, [entry.id])
                cols = [c[0] for c in cursor.description]
                data['emblish_list'] = [
                    dict(zip(cols, row)) for row in cursor.fetchall()
                ]

            return api_response('false', 0, '', '', data, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')