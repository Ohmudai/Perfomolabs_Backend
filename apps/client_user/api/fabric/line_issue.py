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

class CuttingIssueLineListAPI(APIView):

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
                        mas.to_location,
                        mas.to_line,
                        mas.created_at,

                        s.style_no        AS style_no,
                        gmt_c.name        AS gmt_color,
                        part.name         AS part_name

                    FROM mes_cutting_issue_line_mas mas

                    LEFT JOIN mes_style_mas  s      ON s.id      = mas.style_id
                    LEFT JOIN color_mas      gmt_c  ON gmt_c.id  = mas.gmt_color_id
                    LEFT JOIN mes_part_mas   part   ON part.id   = mas.part_id

                    ORDER BY mas.id DESC
                """)

                columns = [col[0] for col in cursor.description]
                rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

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

class SaveCuttingIssueLineAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = json.loads(request.data.get('value'))

            issue_date   = data.get('issue_date')
            style_id     = data.get('style_id')
            gmt_color_id = data.get('gmt_color_id')
            part_id      = data.get('part_id')
            to_location  = data.get('to_location')
            to_line      = data.get('to_line')
            bundle_list  = data.get('bundle_list', [])

            created_by = 1
            updated_by = 1

            selected_bundles = [b for b in bundle_list if b.get('selected') or b.get('checked')]

            if not selected_bundles:
                return JsonResponse({'status': 'error', 'message': 'No bundles selected'}, status=400)

            total_issue = sum(float(b['piece_count']) for b in selected_bundles)

            with connection.cursor() as cursor:

                # ── 1. Generate issue_no ──────────────────────────────────────
                cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM mes_cutting_issue_line_mas")
                next_no  = cursor.fetchone()[0]
                issue_no = str(next_no)

                # ── 2. Insert master ──────────────────────────────────────────
                cursor.execute("""
                    INSERT INTO mes_cutting_issue_line_mas (
                        issue_no, issue_date, total_issue,
                        style_id, gmt_color_id, part_id,
                        to_location, to_line,
                        created_by, updated_by,
                        created_at, updated_at
                    ) VALUES (
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s,
                        %s, %s,
                        NOW(), NOW()
                    )
                """, [
                    issue_no, issue_date, total_issue,
                    style_id, gmt_color_id, part_id,
                    to_location, to_line,
                    created_by, updated_by
                ])

                line_issue_mas_id = cursor.lastrowid

                # ── 3. Insert detail + update bundle stock ────────────────────
                for bundle in selected_bundles:
                    bundle_stk_id = bundle['bundle_stk_id']
                    bundle_no     = bundle['bundle_no']
                    piece_count   = float(bundle['piece_count'])

                    # Insert detail row
                    cursor.execute("""
                        INSERT INTO mes_cutting_issue_line_det (
                            bundle_stk_id, line_issue_mas_id,
                            bundle_no, piece_count,
                            created_by, updated_by,
                            created_at, updated_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, [
                        bundle_stk_id, line_issue_mas_id,
                        bundle_no, piece_count,
                        created_by, updated_by
                    ])

                    # Update issue_line_id in bundle stock
                    cursor.execute("""
                        UPDATE mes_cut_bundle_stk
                        SET issue_line_id = %s
                        WHERE id = %s
                    """, [line_issue_mas_id, bundle_stk_id])

            return JsonResponse({
                'status': 'success',
                'message': 'Cutting Issue to Line saved successfully',
                'issue_no': issue_no,
                'line_issue_mas_id': line_issue_mas_id,
                'total_issue': total_issue,
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)



     
    def post(self,request,style_id,gmt_color_id,fabric_id,part_id,plan_id,issue_id='') :

        if id != '' :
            
            Query = "select id as value, issue_no as name, total_issue as qty from mes_cutting_fabric_issue_mas where id = %s "

            size_data = RawQueryService.fetch_all(Query, [issue_id])
            
        else :
            Query = "select id as value, issue_no as name, total_issue as qty from mes_cutting_fabric_issue_mas where style_id = %s and gmt_color_id = %s and fabric_id = %s and part_id = %s and plan_id = %s and lot_plan_id = %s; "

            size_data = RawQueryService.fetch_all(Query, [style_id,gmt_color_id,fabric_id,part_id,plan_id,0])
        
        
        return api_response('false','', 'success','',size_data,'',200)