from django.db import connection, transaction
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q
from core.services.api_response  import api_response

from rest_framework.views import APIView
from rest_framework.response import Response
from apps.client_user.services.raw_query_service import RawQueryService

from apps.client_user.models.fabric.fab_issue import FabIssueMas, FabIssueChild,MesLayEntry
import json

# =====================================================
# 1. REQUEST DROPDOWN API
# =====================================================
class getLotPlanNoSB(APIView) :
     
    def post(self,request, style_id) :

        Query = "select id as value , id as name from mes_cutting_lot_plan_mas where style_id =  %s;"

        size_data = RawQueryService.fetch_all(Query, [style_id])

        return api_response('false','', 'success','',size_data,'',200)
    


class getLotPlanLayNoSB(APIView) :
     
    def post(self,request, lot_plan_mas_id) :

        Query = "select id as value , id as name from mes_cutting_lot_plan_marker_layers where lot_plan_mas_id =  %s and id not in (select lot_plan_lay_id from mes_cutting_lay_entry_mas);"

        size_data = RawQueryService.fetch_all(Query, [lot_plan_mas_id])

        return api_response('false','', 'success','',size_data,'',200)

# =====================================================
# 2. Lot Plan DETAILS (ROLL LIST FETCH)
# =====================================================
class get_lot_plan_details(APIView):

    def get(self, request, lot_plan_layer_id):

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    -- Layer info
                    layer.id AS layer_id,
                    layer.lay_no,
                    layer.planned_plies,
                    layer.lot_plan_marker_id,

                    -- Lot Plan Master info
                    mas.id AS lot_plan_mas_id,
                    mas.plan_date,
                    mas.lot_no,
                    mas.fab_plan_qty,
                    mas.can_cut_qty,
                    mas.req_total_plies,
                    mas.max_plies,
                    mas.plies_cnt_perc,
                    mas.fabric_color_id,
                    mas.fabric_id,
                    mas.gmt_color_id,
                    mas.plan_id,
                    mas.style_id,
                    mas.part_id,
                    mas.lot_plan_no,
                    mas.po_ids,

                    -- Roll Stock info
                    stk.id AS stk_id,
                    stk.roll_qty,
                    stk.lot_no AS roll_lot_no,
                    stk.utlized_id,
                    stk.planned_plys,
                    stk.used_bit,
                    stk.unused_bit,
                    stk.shade,
                    stk.roll_id,
                    stk.roll_no

                FROM mes_cutting_lot_plan_marker_layers layer

                INNER JOIN mes_cutting_lot_plan_mas mas
                    ON mas.id = layer.lot_plan_mas_id

                LEFT JOIN mes_cutting_fabric_roll_stk stk
                    ON stk.style_id       = mas.style_id
                    AND stk.gmt_color_id  = mas.gmt_color_id
                    AND stk.fabric_color_id = mas.fabric_color_id
                    AND stk.fabric_id     = mas.fabric_id
                    AND stk.part_id       = mas.part_id
                    AND stk.plan_id       = mas.plan_id

                WHERE layer.id = %s and stk.utlized_id = 0;
            """, [lot_plan_layer_id])

            columns = [col[0] for col in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

        if not rows:
            return JsonResponse({"message": "No data found"}, status=404)

        first = rows[0]

        response = {
            # Layer
            "layer_id":             first["layer_id"],
            "lay_no":               first["lay_no"],
            "planned_plies":        first["planned_plies"],
            "lot_plan_marker_id":   first["lot_plan_marker_id"],

            # Lot Plan Master
            "lot_plan_mas_id":      first["lot_plan_mas_id"],
            "plan_date":            first["plan_date"],
            "lot_no":               first["lot_no"],
            "fab_plan_qty":         float(first["fab_plan_qty"]),
            "can_cut_qty":          first["can_cut_qty"],
            "req_total_plies":      first["req_total_plies"],
            "max_plies":            first["max_plies"],
            "plies_cnt_perc":       float(first["plies_cnt_perc"]),
            "fabric_color_id":      first["fabric_color_id"],
            "fabric_id":            first["fabric_id"],
            "gmt_color_id":         first["gmt_color_id"],
            "plan_id":              first["plan_id"],
            "style_id":             first["style_id"],
            "part_id":              first["part_id"],
            "lot_plan_no":          first["lot_plan_no"],
            "po_ids":               first["po_ids"],

            # Matched rolls
            "roll_list": []
        }

        for row in rows:
            if row["stk_id"]:
                response["roll_list"].append({
                    "stk_id":       row["stk_id"],
                    "roll_id":      row["roll_id"],
                    "roll_lot_no":  row["roll_lot_no"],
                    "roll_no":      row["roll_no"],
                    "roll_qty":     float(row["roll_qty"]),
                    "planned_plys": row["planned_plys"],
                    "utlized_id":   row["utlized_id"],
                    "used_bit":     row["used_bit"],
                    "unused_bit":   str(row["unused_bit"]) if row["unused_bit"] else None,
                    "shade":        row["shade"],
                    "selected":     False
                })

        return JsonResponse(response, safe=False)

# =====================================================
# 3. SAVE API
# =====================================================
import uuid
from django.db import connection, transaction
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http import JsonResponse
import json
from datetime import date





class LayEntryListAPI(APIView):

    def post(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        mas.id,
                        date,
                        total_issue,
                        total_no_of_ply,
                        total_used_bit,
                        total_unused_bit,              
                               
                        s.style_no        AS style_no,
                        lay.lay_no        AS lay_no,
                        p.plan_no         AS plan_no,
                        gmt_c.name        AS gmt_color,
                        fab.name          AS fabric_name,
                        fab_c.name        AS fabric_color                   
                                      
                    FROM mes_cutting_lay_entry_mas mas
                               
                    LEFT JOIN mes_style_mas       s     ON s.id     = mas.style_id
                    LEFT JOIN mes_priority_plan_mas p   ON p.id     = mas.plan_id
                    LEFT JOIN color_mas            gmt_c ON gmt_c.id = mas.gmt_color_id
                    LEFT JOIN mes_fabric_mas       fab   ON fab.id   = mas.fabric_id
                    LEFT JOIN color_mas            fab_c ON fab_c.id = mas.fabric_color_id        
                    LEFT JOIN mes_cutting_lot_plan_marker_layers       lay  ON lay.id  = mas.lot_plan_lay_id
                                          
                    ORDER BY id DESC
                """)
                cols = [c[0] for c in cursor.description]
                rows = [dict(zip(cols, r)) for r in cursor.fetchall()]

            return JsonResponse({'status': 'success', 'data': rows})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})


class LayEntrySaveAPI(APIView):

    @transaction.atomic
    def post(self, request):
        try:
            data             = json.loads(request.data.get('value'))
            roll_list        = data.get('roll_list', [])
            total_issue      = float(data.get('total_issue',      0))
            total_no_of_ply  = float(data.get('total_no_of_ply',  0))
            total_used_bit   = float(data.get('total_used_bit',   0))
            total_unused_bit = float(data.get('total_unused_bit', 0))

            with connection.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO mes_cutting_lay_entry_mas (
                        date, style_id, lot_plan_id, lot_plan_lay_id,
                        plan_id, fabric_id, fabric_color_id, gmt_color_id,
                        planned_plies, total_issue, total_no_of_ply,
                        total_used_bit, total_unused_bit,part_id,time,
                        created_at, updated_at
                    )
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
                """, [
                    data.get('date'),
                    data.get('style_id'),
                    data.get('lot_plan_id'),
                    data.get('lot_plan_lay_id'),
                    data.get('plan_id'),
                    data.get('fabric_id'),
                    data.get('fabric_color_id'),
                    data.get('gmt_color_id'),
                    data.get('planned_plies'),
                    total_issue,
                    total_no_of_ply,
                    total_used_bit,
                    total_unused_bit,
                    data.get('part_id'),
                    data.get('time')
                ])

                lay_id = cursor.lastrowid

                for r in roll_list:

                    # get PK id from stock table
                    cursor.execute("""
                        SELECT id FROM mes_cutting_fabric_roll_stk
                        WHERE roll_id = %s
                    """, [r['roll_id']])

                    stk_row = cursor.fetchone()
                    if not stk_row:
                        raise Exception(f"Stock not found for roll_id: {r['roll_id']}")

                    stk_id = stk_row[0]

                    cursor.execute("""
                        INSERT INTO mes_cutting_lay_entry_det (
                            lay_entry_id, roll_id, roll_no, lot_no, shade,
                            roll_wt, no_of_ply, used_end_bit, unused_end_bit
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """, [
                        lay_id,
                        stk_id,
                        r['roll_no'],
                        r['lot_no'],
                        r.get('shade', ''),
                        r['roll_wt'],
                        r.get('no_of_ply',      0),
                        r.get('used_end_bit',   0),
                        r.get('unused_end_bit', 0)
                    ])

                    cursor.execute("""
                        UPDATE mes_cutting_fabric_roll_stk
                        SET utlized_id = %s,
                            cutted_plys   = %s,
                            used_bit   = %s,
                            unused_bit = %s,
                            updated_at = NOW()
                        WHERE id = %s
                    """, [
                        lay_id,
                        r.get('no_of_ply',   0),
                        r.get('used_end_bit',   0),
                        r.get('unused_end_bit', 0),
                        stk_id
                    ])

            return JsonResponse({'status': 'success', 'lay_id': lay_id})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})


class LayEntryUpdateAPI(APIView):

    @transaction.atomic
    def put(self, request, lay_id):
        try:
            data             = json.loads(request.data.get('value'))
            roll_list        = data.get('roll_list', [])
            total_issue      = float(data.get('total_issue',      0))
            total_no_of_ply  = float(data.get('total_no_of_ply',  0))
            total_used_bit   = float(data.get('total_used_bit',   0))
            total_unused_bit = float(data.get('total_unused_bit', 0))

            with connection.cursor() as cursor:

                cursor.execute("""
                    UPDATE mes_cutting_lay_entry_mas
                    SET total_issue      = %s,
                        total_no_of_ply  = %s,
                        total_used_bit   = %s,
                        total_unused_bit = %s,
                        updated_at       = NOW()
                    WHERE id = %s
                """, [
                    total_issue,
                    total_no_of_ply,
                    total_used_bit,
                    total_unused_bit,
                    lay_id
                ])

                for r in roll_list:
                    if not r.get('id'):
                        continue

                    cursor.execute("""
                        UPDATE mes_cutting_lay_entry_det
                        SET no_of_ply      = %s,
                            used_end_bit   = %s,
                            unused_end_bit = %s
                        WHERE id = %s
                    """, [
                        r.get('no_of_ply',      0),
                        r.get('used_end_bit',   0),
                        r.get('unused_end_bit', 0),
                        r['id']
                    ])

                    if not r.get('roll_id'):
                        continue

                    cursor.execute("""
                        UPDATE mes_cutting_fabric_roll_stk
                        SET utlized_id = %s,
                            used_bit   = %s,
                            unused_bit = %s,
                            updated_at = NOW()
                        WHERE roll_id = %s
                    """, [
                        lay_id,
                        r.get('used_end_bit',   0),
                        r.get('unused_end_bit', 0),
                        r['roll_id']
                    ])

            return JsonResponse({'status': 'success', 'message': 'Updated successfully'})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
        
class LayEntryEditGetAPI(APIView):

    def get(self, request, lay_id):
        try:
            with connection.cursor() as cursor:

                # MASTER
                cursor.execute("""
                    SELECT *
                    FROM mes_cutting_lay_entry_mas
                    WHERE id = %s
                """, [lay_id])

                cols = [c[0] for c in cursor.description]
                master = dict(zip(cols, cursor.fetchone()))

                # DETAILS
                cursor.execute("""
                    SELECT 
                        det.id,
                        det.roll_id,
                        det.roll_no,
                        det.lot_no,
                        det.shade,
                        det.roll_wt,
                        det.no_of_ply,
                        det.used_end_bit,
                        det.unused_end_bit
                    FROM mes_cutting_lay_entry_det det
                    WHERE det.lay_entry_id = %s
                """, [lay_id])

                dcols = [c[0] for c in cursor.description]
                rolls = [dict(zip(dcols, r)) for r in cursor.fetchall()]

            return JsonResponse({
                'status': 'success',
                'master': master,
                'roll_list': rolls
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})