from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.client_user.models.fabric.defect_mas import MesDefectMas
from django.db import connection
from core.services.api_response  import api_response
from apps.client_user.models.fabric.roll_inspection_entry import RollInspectionEntry
from apps.client_user.models.fabric.roll_inspection_defect import RollInspectionDefect
from django.db import transaction
from django.http import JsonResponse
from django.db import connection
import json
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from apps.client_user.services.raw_query_service import RawQueryService
from rest_framework import status
from core.services.auth_service import AuthService
from django.shortcuts import get_object_or_404

@api_view(['GET'])
def get_inspection_init(request, qr_id):
   
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                d.id as roll_id,
                d.roll_no,
                d.roll_wt,
                m.id as grn_id,
                m.lot_no,
                m.fab_color,
                m.fab_name,
                m.fab_type,
                m.fab_width,
                m.grn_party
            FROM mes_fab_grn_det d
            JOIN mes_fab_grn_mas m 
                ON d.fab_grn_id = m.id
            WHERE d.id = %s
        """, [qr_id])

        row = cursor.fetchone()

   
    if not row:
        return api_response('false', 1, 'Invalid QR', '', {}, '')

  
    roll_data = {
        "roll_id": row[0],
        "roll_no": row[1],
        "roll_wt": row[2],
        "grn_id": row[3],
        "lot_no": row[4],
        "fab_color": row[5],
        "fab_name": row[6],
        "fab_type": row[7],
        "fab_width": row[8],
        "grn_party": row[9],
    }

  
    defects = list(
        MesDefectMas.objects.filter(type='fabric', status=True)
        .values('id', 'name', 'type')
    )
   
    data = {
        "roll": roll_data,
        "defects": defects
    }

    return api_response('true', 0, 'success', '', data, '')


@api_view(['POST'])
def save_inspection(request):

    try:
       
        data = json.loads(request.data.get('value'))

        qr_id = data.get('qr_id')
    
        if RollInspectionEntry.objects.filter(qr_id=qr_id).exists():
            return api_response('false', 1, 'Already inspected', '', {}, '')

        with transaction.atomic():
        
            inspection = RollInspectionEntry.objects.create(
                qr_id=qr_id,
                required_width=data.get('requiredWidth'),
                act_width=data.get('actWidth'),
                shade=data.get('shade'),
                gsm=data.get('gsm'),
                length=data.get('length'),
                short_qty=data.get('shortQty'),
                created_by='admin',
                updated_by='admin'
            )
        
            defects = data.get('defects', [])

            for d in defects:
                RollInspectionDefect.objects.create(
                    inspection=inspection,
                    defect_id=d.get('defect_id'),
                    count=d.get('count', 0),
                    image=None  
                )

        return api_response('true', 0, 'Saved successfully', '', {}, '')

    except Exception as e:
        return api_response('false', 1, str(e), '', {}, '')


from django.http import JsonResponse
from django.db import connection
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


class FabricInsepctionDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        try:
            grn_id = id

            if not grn_id:
                return JsonResponse({
                    "status": False,
                    "message": "grn_id is required"
                })

            with connection.cursor() as cursor:

                query = """
                    SELECT                  
                        det.id AS det_id,
                        det.roll_no,
                        det.roll_wt,
                        entry.id AS inspection_id,
                        entry.act_width,
                        entry.gsm,
                        entry.length,
                        entry.short_qty,
                        entry.status,
                        COALESCE(SUM(def.count), 0) AS total_defect_points,
                        CASE 
                            WHEN entry.length > 0 
                            THEN ROUND((SUM(def.count) / entry.length) * (36/entry.act_width) * 100, 2)
                            ELSE 0
                        END AS points_per_100,
                        JSON_ARRAYAGG(
                            JSON_OBJECT(
                                'defect_name', dm.name,
                                'points', def.count
                            )
                        ) AS defect_details
                    FROM mes_fab_grn_mas mas
                    LEFT JOIN mes_fab_grn_det det 
                        ON det.fab_grn_id = mas.id
                    LEFT JOIN roll_inspection_entry entry 
                        ON entry.qr_id = det.id
                    LEFT JOIN roll_inspection_defect def 
                        ON def.inspection_id = entry.id
                    LEFT JOIN mes_defect_mas dm
                        ON dm.id = def.defect_id
                    WHERE mas.id = %s  
                    AND entry.id IS NOT NULL
                    GROUP BY                    
                        det.id,
                        det.roll_no,
                        det.roll_wt,
                        entry.id,
                        entry.act_width,
                        entry.gsm,
                        entry.length,
                        entry.short_qty,
                        entry.status
                    ORDER BY det.id DESC;
                """

                cursor.execute(query, [grn_id])
                roll_columns = [col[0] for col in cursor.description]
                roll_rows = cursor.fetchall()

                roll_data = []
                accepted_count = 0
                rejected_count = 0

                import json

                for row in roll_rows:
                    row_dict = dict(zip(roll_columns, row))

                    if row_dict.get("defect_details"):
                        try:
                            row_dict["defect_details"] = json.loads(row_dict["defect_details"])
                        except:
                            row_dict["defect_details"] = []
                    else:
                        row_dict["defect_details"] = []

                    points = float(row_dict.get("points_per_100") or 0)

                    if points <= 15:
                        grade = 'A'
                    elif 15 < points <= 25:
                        grade = 'B'
                    elif 25 < points <= 40:
                        grade = 'C'
                    else:
                        grade = 'C'

                    if points <= 28:
                        status = 'Accepted'
                        accepted_count += 1
                    else:
                        status = 'Rejected'
                        rejected_count += 1

                    row_dict["grade"] = grade
                    row_dict["final_status"] = status

                    roll_data.append(row_dict)

                mas_query = "SELECT * FROM mes_fab_grn_mas WHERE id = %s;"
                cursor.execute(mas_query, [grn_id])
                mas_columns = [col[0] for col in cursor.description]
                mas_rows = cursor.fetchall()
                mas_data = [dict(zip(mas_columns, row)) for row in mas_rows]

                summary_query = """
                    SELECT 
                        COALESCE(SUM(def.count), 0) AS total_defects,
                        COALESCE(SUM(entry.length), 0) AS total_length,
                        CASE 
                            WHEN SUM(entry.length) > 0 AND AVG(entry.act_width) > 0
                            THEN ROUND(
                                (SUM(def.count) / SUM(entry.length)) * (36 / AVG(entry.act_width)) * 100, 
                                2
                            )
                            ELSE 0
                        END AS points_per_100,
                        AVG(entry.act_width) AS act_width,
                        mas.no_of_rolls AS rec_roll,
                        COUNT(DISTINCT entry.id) AS ins_roll
                    FROM mes_fab_grn_mas mas
                    LEFT JOIN mes_fab_grn_det det 
                        ON det.fab_grn_id = mas.id
                    LEFT JOIN roll_inspection_entry entry 
                        ON entry.qr_id = det.id
                    LEFT JOIN roll_inspection_defect def 
                        ON def.inspection_id = entry.id
                    WHERE mas.id = %s
                    AND entry.id IS NOT NULL;
                """

                cursor.execute(summary_query, [grn_id])
                summary_columns = [col[0] for col in cursor.description]
                summary_row = cursor.fetchone()
                summary_data = dict(zip(summary_columns, summary_row)) if summary_row else {}

                points = float(summary_data.get("points_per_100") or 0)

                if points <= 15:
                    grade = "A"
                elif points <= 25:
                    grade = "B"
                elif points <= 40:
                    grade = "C"
                else:
                    grade = "D"

                status = "Accepted" if points <= 28 else "Rejected"

                summary_data["grade"] = grade
                summary_data["final_status"] = status
                summary_data["accepted_rolls"] = accepted_count
                summary_data["rejected_rolls"] = rejected_count

            return JsonResponse({
                "status": True,
                "data": roll_data,
                "mas_data": mas_data[0] if mas_data else {},
                "summary": summary_data
            })

        except Exception as e:
            return JsonResponse({
                "status": False,
                "message": str(e)
            })

class getRackSB(APIView) :
     
    def post(self,request) :

        Query = "select mes_rack_line_details.id as value,rack_name as name from mes_rack_line_details left join mes_rack_mas on mes_rack_mas.id =  mes_rack_line_details.rack_id where mes_rack_mas.status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200) 