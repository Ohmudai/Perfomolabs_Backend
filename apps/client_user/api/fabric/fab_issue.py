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
class GetReqNoSB(APIView):

    def get(self, request):
        search = request.GET.get('search', '')

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    id AS value,
                    id AS name
                FROM mes_cutting_fabric_req_mas
                WHERE id LIKE %s
                ORDER BY id DESC
                LIMIT 50
            """, [f"%{search}%"])

            columns = [col[0] for col in cursor.description]
            data = [dict(zip(columns, row)) for row in cursor.fetchall()]

        return JsonResponse(data, safe=False)


# =====================================================
# 2. REQUEST DETAILS (ROLL LIST FETCH)
# =====================================================
class get_request_details(APIView):

    def get(self, request, req_id):

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    req.id AS req_id,
                    req.request_date,
                    req.request_to,
                    req.request_from,
                    req.request_person,
                    req.req_qty,
                    req.fabric_color_id,
                    req.fabric_id,
                    req.plan_id,
                    req.gmt_color_id,
                    req.req_qty,

                    grn.id AS grn_id,
                    grn.lot_no,

                    det.id AS roll_id,
                    det.roll_no,
                    det.roll_wt,
                    rack_line.rack_name,
                    ifnull(insepction.shade,'') as shade,

                    rack.rack_id

                FROM mes_cutting_fabric_req_mas req

                inner JOIN mes_fab_grn_mas grn 
                    ON grn.style_id = req.style_id
                    AND grn.fab_id = req.fabric_id
                    AND grn.fab_color_id = req.fabric_color_id

                inner JOIN mes_fab_grn_det det 
                    ON det.fab_grn_id = grn.id

                LEFT JOIN mes_rack_allocation rack 
                    ON rack.roll_id = det.id
                
                LEFT JOIN mes_rack_line_details rack_line
                 ON rack_line.id = rack.rack_id
                           
                LEFT JOIN roll_inspection_entry insepction
                 ON insepction.qr_id = det.id

                WHERE req.id = %s;
            """, [req_id])

            columns = [col[0] for col in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

        if not rows:
            return JsonResponse({"message": "No data found"}, status=404)

        response = {
            "req_id": rows[0]["req_id"],
            "request_date": rows[0]["request_date"],
            "request_to": rows[0]["request_to"],
            "request_from": rows[0]["request_from"],
            "request_person": rows[0]["request_person"],
            "req_qty": rows[0]["req_qty"],
            "fabric_color_id": rows[0]["fabric_color_id"],
            "fabric_id": rows[0]["fabric_id"],
            "plan_id": rows[0]["plan_id"],
            "gmt_color_id": rows[0]["gmt_color_id"],
            "roll_list": []
        }

        for row in rows:
            if row["roll_id"]:
                response["roll_list"].append({
                    "roll_id": row["roll_id"],
                    "lot_no": row["lot_no"],
                    "roll_no": row["roll_no"],
                    "rack_name": row["rack_name"],
                    "roll_wt": float(row["roll_wt"]),
                    "rack_id": row["rack_id"],
                    "shade": row["shade"],
                    "selected": False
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




class FabricIssueListAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        mas.id,
                        mas.issue_no,
                        mas.issue_date,
                        mas.total_issue,
                        mas.created_at,

                        s.style_no        AS style_no,
                        p.plan_no         AS plan_no,
                        gmt_c.name        AS gmt_color,
                        fab.name          AS fabric_name,
                        fab_c.name        AS fabric_color,
                        part.name         AS part_name

                    FROM mes_cutting_fabric_issue_mas mas

                    LEFT JOIN mes_style_mas       s     ON s.id     = mas.style_id
                    LEFT JOIN mes_priority_plan_mas p   ON p.id     = mas.plan_id
                    LEFT JOIN color_mas            gmt_c ON gmt_c.id = mas.gmt_color_id
                    LEFT JOIN mes_fabric_mas       fab   ON fab.id   = mas.fabric_id
                    LEFT JOIN color_mas            fab_c ON fab_c.id = mas.fabric_color_id
                    LEFT JOIN mes_part_mas         part  ON part.id  = mas.part_id

                    ORDER BY mas.id DESC
                """)

                columns = [col[0] for col in cursor.description]
                rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

            # serialize dates
            for row in rows:
                if row.get('issue_date'):
                    row['issue_date'] = str(row['issue_date'])
                if row.get('created_at'):
                    row['created_at'] = str(row['created_at'])

            return JsonResponse({
                'status': 'success',
                'data': rows
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


class FabricIssueEditGetAPI(APIView):
    """GET — load master + roll list for edit page"""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, issue_id):
        try:
            with connection.cursor() as cursor:

                # ── Master ────────────────────────────────────────────────────
                cursor.execute("""
                    SELECT
                        mas.id,
                        mas.issue_no,
                        mas.issue_date,
                        mas.total_issue,
                        req.req_qty as fab_req_qty,
                        mas.style_id,
                        mas.plan_id,
                        mas.gmt_color_id,
                        mas.fabric_id,
                        mas.fabric_color_id,
                        mas.req_id,
                        mas.part_id,

                        s.style_no        AS style_no,
                        p.plan_no         AS plan_no,
                        gmt_c.name        AS gmt_color,
                        fab.name          AS fabric_name,
                        fab_c.name        AS fabric_color,
                        part.name         AS part_name
                       

                    FROM mes_cutting_fabric_issue_mas mas

                    LEFT JOIN mes_style_mas        s     ON s.id      = mas.style_id
                    LEFT JOIN mes_priority_plan_mas p    ON p.id      = mas.plan_id
                    LEFT JOIN color_mas             gmt_c ON gmt_c.id = mas.gmt_color_id
                    LEFT JOIN mes_fabric_mas        fab   ON fab.id    = mas.fabric_id
                    LEFT JOIN color_mas             fab_c ON fab_c.id  = mas.fabric_color_id
                    LEFT JOIN mes_part_mas          part  ON part.id   = mas.part_id
                    LEFT JOIN mes_cutting_fabric_req_mas req  on  req.id = mas.req_id     
                   

                    WHERE mas.id = %s
                """, [issue_id])

                cols = [c[0] for c in cursor.description]
                master_row = cursor.fetchone()

                if not master_row:
                    return JsonResponse({'status': 'error', 'message': 'Record not found'}, status=404)

                master = dict(zip(cols, master_row))
                if master.get('issue_date'):
                    master['issue_date'] = str(master['issue_date'])

                # ── Detail (rolls) ────────────────────────────────────────────
                cursor.execute("""
                    SELECT
                        det.id          AS det_id,
                        det.roll_id,
                        det.roll_no,
                        det.roll_wt,

                        grn.lot_no,

                        rack_line.rack_name,
                        rack_line.id    AS rack_id,
                        ifnull(insepction.shade,'') as shade

                    FROM mes_cutting_fabric_issue_det det

                    LEFT JOIN mes_fab_grn_det       gd        ON gd.id          = det.roll_id
                    LEFT JOIN mes_fab_grn_mas        grn       ON grn.id         = gd.fab_grn_id
                    LEFT JOIN mes_rack_allocation    rack      ON rack.roll_id   = det.roll_id
                    LEFT JOIN mes_rack_line_details  rack_line ON rack_line.id   = rack.rack_id
                    LEFT JOIN roll_inspection_entry insepction ON insepction.qr_id = gd.id

                    WHERE det.fab_issue_mas_id = %s
                """, [issue_id])

                det_cols = [c[0] for c in cursor.description]
                detail_rows = [dict(zip(det_cols, row)) for row in cursor.fetchall()]

                for r in detail_rows:
                    r['roll_wt'] = float(r['roll_wt']) if r.get('roll_wt') else 0
                    r['checked'] = True

            return JsonResponse({
                'status': 'success',
                'master': master,
                'roll_list': detail_rows
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)



class SaveFabricIssueAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = json.loads(request.data.get('value'))

            issue_date      = data.get('issue_date')
            style_id        = data.get('style_id')
            plan_id         = data.get('plan_id')
            gmt_color_id    = data.get('gmt_color_id')
            fabric_id       = data.get('fabric_id')
            fabric_color_id = data.get('fabric_color_id')
            req_id          = data.get('req_id')
            part_id         = data.get('part_id')
            roll_list       = data.get('roll_list', [])

            created_by = 1
            updated_by = 1

            selected_rolls = [r for r in roll_list if r.get('selected') or r.get('checked')]

            if not selected_rolls:
                return JsonResponse({'status': 'error', 'message': 'No rolls selected'}, status=400)

            total_issue = sum(float(r['roll_wt']) for r in selected_rolls)

            with connection.cursor() as cursor:

                # ── 0. Get current req_mas values ─────────────────────────────
                cursor.execute("""
                    SELECT req_qty, issue_qty, issue_bal_qty
                    FROM mes_cutting_fabric_req_mas
                    WHERE id = %s
                """, [req_id])

                req_row = cursor.fetchone()
                if not req_row:
                    return JsonResponse({'status': 'error', 'message': 'Request not found'}, status=404)

                req_qty, current_issue_qty, current_bal_qty = req_row
                req_qty           = float(req_qty)
                current_issue_qty = float(current_issue_qty)
                new_issue_qty     = current_issue_qty + total_issue
                new_bal_qty       = req_qty - new_issue_qty

                # ── 1. Generate issue_no ──────────────────────────────────────
                cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM mes_cutting_fabric_issue_mas")
                next_no  = cursor.fetchone()[0]
                issue_no = str(next_no)

                # ── 2. Insert master ──────────────────────────────────────────
                cursor.execute("""
                    INSERT INTO mes_cutting_fabric_issue_mas (
                        issue_no, issue_date, total_issue,
                        style_id, plan_id, gmt_color_id,
                        fabric_id, fabric_color_id,
                        req_id, part_id,
                        created_by, updated_by,
                        created_at, updated_at
                    ) VALUES (
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s,
                        %s, %s,
                        %s, %s,
                        NOW(), NOW()
                    )
                """, [
                    issue_no, issue_date, total_issue,
                    style_id, plan_id, gmt_color_id,
                    fabric_id, fabric_color_id,
                    req_id, part_id,
                    created_by, updated_by
                ])

                fab_issue_mas_id = cursor.lastrowid

                # ── 3. Insert detail + stock + set rack allocation ────────────
                for roll in selected_rolls:
                    roll_id = roll['roll_id']
                    roll_no = roll['roll_no']
                    roll_wt = float(roll['roll_wt'])

                    cursor.execute("""
                        INSERT INTO mes_cutting_fabric_issue_det (
                            roll_id, roll_no, roll_wt,
                            fab_issue_mas_id,
                            created_by, updated_by,
                            created_at, updated_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, [roll_id, roll_no, roll_wt, fab_issue_mas_id, created_by, updated_by])

                    cursor.execute("""
                        INSERT INTO mes_cutting_fabric_roll_stk (
                            roll_id, roll_qty, lot_no,roll_no,shade,
                            style_id, plan_id, gmt_color_id,
                            fabric_id, fabric_color_id, part_id,
                            utlized_id, planned_plys, used_bit,
                            created_by, updated_by,
                            created_at, updated_at
                        ) VALUES (
                            %s, %s, %s,%s,%s,
                            %s, %s, %s,
                            %s, %s, %s,
                            0, 0, 0,
                            %s, %s,
                            NOW(), NOW()
                        )
                    """, [
                        roll_id, roll_wt, roll.get('lot_no', ''), roll_no,roll.get('shade', ''),
                        style_id, plan_id, gmt_color_id,
                        fabric_id, fabric_color_id, part_id,
                        created_by, updated_by
                    ])

                    # ✅ Set fab_issue_id in rack allocation
                    cursor.execute("""
                        UPDATE mes_rack_allocation
                        SET fab_issue_id = %s
                        WHERE roll_id = %s
                    """, [fab_issue_mas_id, roll_id])

                # ── 4. Update req_mas ─────────────────────────────────────────
                cursor.execute("""
                    UPDATE mes_cutting_fabric_req_mas SET
                        issue_qty     = %s,
                        issue_bal_qty = %s,
                        updated_by    = %s,
                        updated_at    = NOW()
                    WHERE id = %s
                """, [new_issue_qty, new_bal_qty, updated_by, req_id])

            return JsonResponse({
                'status': 'success',
                'message': 'Fabric Issue saved successfully',
                'issue_no': issue_no,
                'fab_issue_mas_id': fab_issue_mas_id,
                'total_issue': total_issue,
                'new_issue_qty': new_issue_qty,
                'new_bal_qty': new_bal_qty
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


class FabricIssueUpdateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def put(self, request, issue_id):
        try:
            data = json.loads(request.data.get('value'))

            issue_date      = data.get('issue_date')
            style_id        = data.get('style_id')
            plan_id         = data.get('plan_id')
            gmt_color_id    = data.get('gmt_color_id')
            fabric_id       = data.get('fabric_id')
            fabric_color_id = data.get('fabric_color_id')
            req_id          = data.get('req_id')
            part_id         = data.get('part_id')
            roll_list       = data.get('roll_list', [])

            updated_by = 1

            selected_rolls = [r for r in roll_list if r.get('selected') or r.get('checked')]

            if not selected_rolls:
                return JsonResponse({'status': 'error', 'message': 'No rolls selected'}, status=400)

            new_total_issue = sum(float(r['roll_wt']) for r in selected_rolls)

            # roll_ids that are selected in this update
            selected_roll_ids = [r['roll_id'] for r in selected_rolls]

            with connection.cursor() as cursor:

                # ── 0. Get old issue total ────────────────────────────────────
                cursor.execute("""
                    SELECT total_issue FROM mes_cutting_fabric_issue_mas
                    WHERE id = %s
                """, [issue_id])

                old_row = cursor.fetchone()
                if not old_row:
                    return JsonResponse({'status': 'error', 'message': 'Issue not found'}, status=404)

                old_total_issue = float(old_row[0])

                # ── 0b. Get req_mas values ────────────────────────────────────
                cursor.execute("""
                    SELECT req_qty, issue_qty, issue_bal_qty
                    FROM mes_cutting_fabric_req_mas
                    WHERE id = %s
                """, [req_id])

                req_row = cursor.fetchone()
                if not req_row:
                    return JsonResponse({'status': 'error', 'message': 'Request not found'}, status=404)

                req_qty, current_issue_qty, current_bal_qty = req_row
                req_qty           = float(req_qty)
                current_issue_qty = float(current_issue_qty)
                new_issue_qty     = (current_issue_qty - old_total_issue) + new_total_issue
                new_bal_qty       = req_qty - new_issue_qty

                # ── 0c. Get old roll_ids before delete ────────────────────────
                cursor.execute("""
                    SELECT roll_id FROM mes_cutting_fabric_issue_det
                    WHERE fab_issue_mas_id = %s
                """, [issue_id])

                old_roll_ids = [row[0] for row in cursor.fetchall()]

                # rolls that were in old issue but NOT in new selection → clear
                removed_roll_ids = [rid for rid in old_roll_ids if rid not in selected_roll_ids]

                # ── 1. Update master ──────────────────────────────────────────
                cursor.execute("""
                    UPDATE mes_cutting_fabric_issue_mas SET
                        issue_date      = %s,
                        total_issue     = %s,
                        style_id        = %s,
                        plan_id         = %s,
                        gmt_color_id    = %s,
                        fabric_id       = %s,
                        fabric_color_id = %s,
                        req_id          = %s,
                        part_id         = %s,
                        updated_by      = %s,
                        updated_at      = NOW()
                    WHERE id = %s
                """, [
                    issue_date, new_total_issue,
                    style_id, plan_id, gmt_color_id,
                    fabric_id, fabric_color_id,
                    req_id, part_id,
                    updated_by, issue_id
                ])

                # ── 2. Clear fab_issue_id for removed rolls ───────────────────
                if removed_roll_ids:
                    placeholders = ','.join(['%s'] * len(removed_roll_ids))
                    cursor.execute(f"""
                        UPDATE mes_rack_allocation
                        SET fab_issue_id = NULL
                        WHERE roll_id IN ({placeholders})
                    """, removed_roll_ids)

                # ── 3. Delete old detail + stock ──────────────────────────────
                cursor.execute("""
                    DELETE FROM mes_cutting_fabric_roll_stk
                    WHERE roll_id IN (
                        SELECT roll_id FROM mes_cutting_fabric_issue_det
                        WHERE fab_issue_mas_id = %s
                    )
                """, [issue_id])

                cursor.execute("""
                    DELETE FROM mes_cutting_fabric_issue_det
                    WHERE fab_issue_mas_id = %s
                """, [issue_id])

                # ── 4. Re-insert detail + stock + set rack allocation ─────────
                for roll in selected_rolls:
                    roll_id = roll['roll_id']
                    roll_no = roll['roll_no']
                    roll_wt = float(roll['roll_wt'])

                    cursor.execute("""
                        INSERT INTO mes_cutting_fabric_issue_det (
                            roll_id, roll_no, roll_wt,
                            fab_issue_mas_id,
                            created_by, updated_by,
                            created_at, updated_at
                        ) VALUES (%s, %s, %s, %s, 1, %s, NOW(), NOW())
                    """, [roll_id, roll_no, roll_wt, issue_id, updated_by])

                    cursor.execute("""
                        INSERT INTO mes_cutting_fabric_roll_stk (
                            roll_id, roll_qty, lot_no,roll_no,shade,
                            style_id, plan_id, gmt_color_id,
                            fabric_id, fabric_color_id, part_id,
                            utlized_id, planned_plys, used_bit,
                            created_by, updated_by,
                            created_at, updated_at
                        ) VALUES (
                            %s, %s, %s,%s,%s,
                            %s, %s, %s,
                            %s, %s, %s,
                            0, 0, 0,
                            1, %s,
                            NOW(), NOW()
                        )
                    """, [
                        roll_id, roll_wt, roll.get('lot_no', ''),roll_no,roll.get('shade', ''),
                        style_id, plan_id, gmt_color_id,
                        fabric_id, fabric_color_id, part_id,
                        updated_by
                    ])

                    # ✅ Set fab_issue_id for selected rolls
                    cursor.execute("""
                        UPDATE mes_rack_allocation
                        SET fab_issue_id = %s
                        WHERE roll_id = %s
                    """, [issue_id, roll_id])

                # ── 5. Update req_mas ─────────────────────────────────────────
                cursor.execute("""
                    UPDATE mes_cutting_fabric_req_mas SET
                        issue_qty     = %s,
                        issue_bal_qty = %s,
                        updated_by    = %s,
                        updated_at    = NOW()
                    WHERE id = %s
                """, [new_issue_qty, new_bal_qty, updated_by, req_id])

            return JsonResponse({
                'status': 'success',
                'message': 'Fabric Issue updated successfully',
                'total_issue': new_total_issue,
                'new_issue_qty': new_issue_qty,
                'new_bal_qty': new_bal_qty
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
        

class getIssueSB(APIView) :
     
    def post(self,request,style_id,gmt_color_id,fabric_id,part_id,plan_id,issue_id='') :

        if id != '' :
            
            Query = "select id as value, issue_no as name, total_issue as qty from mes_cutting_fabric_issue_mas where id = %s "

            size_data = RawQueryService.fetch_all(Query, [issue_id])
            
        else :
            Query = "select id as value, issue_no as name, total_issue as qty from mes_cutting_fabric_issue_mas where style_id = %s and gmt_color_id = %s and fabric_id = %s and part_id = %s and plan_id = %s and lot_plan_id = %s; "

            size_data = RawQueryService.fetch_all(Query, [style_id,gmt_color_id,fabric_id,part_id,plan_id,0])
        
        
        return api_response('false','', 'success','',size_data,'',200)