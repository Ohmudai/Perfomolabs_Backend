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



def get_fabric_inspection_report(request):
    try:
        with connection.cursor() as cursor:

            query = """
                SELECT 
                    mas.id AS grn_id,
                    entry.id AS roll_id,
                    entry.roll_no,
                    entry.fabric,
                    entry.length,

                    COALESCE(SUM(defect.points), 0) AS total_points,

                    CASE 
                        WHEN entry.length > 0 
                        THEN ROUND((SUM(defect.points) * 100.0 / entry.length), 2)
                        ELSE 0
                    END AS points_per_100

                FROM mes_fab_grn_mas mas

                LEFT JOIN mes_fab_grn_det det 
                    ON det.fab_po_id = mas.id

                LEFT JOIN roll_inspection_entry entry 
                    ON entry.qr_id = det.id

                LEFT JOIN roll_inspection_defect defect 
                    ON defect.roll_id = entry.id

                GROUP BY entry.id, mas.id, entry.roll_no, entry.fabric, entry.length

                ORDER BY entry.id DESC
            """

            query += " WHERE mas.id = %s "
            cursor.execute(query, [grn_id])
           
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

            data = []
            for row in rows:
                data.append(dict(zip(columns, row)))

        return JsonResponse({
            "status": True,
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "status": False,
            "message": str(e)
        })        