from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.client_user.models.fabric.defect_mas import MesDefectMas
from django.db import connection
from core.services.api_response import api_response
from apps.client_user.models.fabric.bundle_inspection_entry import BundleInspectionEntry
from apps.client_user.models.fabric.bundle_inspection_defect import BundleInspectionDefect
from django.db import transaction
from django.http import JsonResponse
from django.db import connection
import json
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.mixins.user_mixin import UserMixin


@api_view(['GET'])
def get_cutting_inspection_init(request, qr_id):

    tenant_id = request.tenant.id

    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT 
                d.id as bundle_id,
                d.roll_no as bundle_no,
                d.roll_wt as bundle_wt,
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
            AND d.tenant_id = %s
            AND m.tenant_id = %s
        """, [qr_id, tenant_id, tenant_id])

        row = cursor.fetchone()

    if not row:
        return api_response(
            'false',
            1,
            'Invalid QR',
            '',
            {},
            ''
        )

    bundle_data = {
        "bundle_id": row[0],
        "bundle_no": row[1],
        "bundle_wt": row[2],
        "grn_id": row[3],
        "lot_no": row[4],
        "fab_color": row[5],
        "fab_name": row[6],
        "fab_type": row[7],
        "fab_width": row[8],
        "grn_party": row[9],
    }

    defects = list(
        MesDefectMas.objects.filter(
            type='fabric',
            status=True,
            tenant_id=tenant_id
        ).values(
            'id',
            'name',
            'type'
        )
    )

    data = {
        "bundle": bundle_data,
        "defects": defects
    }

    return api_response(
        'true',
        0,
        'success',
        '',
        data,
        ''
    )


@api_view(['POST'])
def save_cutting_inspection(request):

    tenant_id = request.tenant.id

    try:

        data = json.loads(request.data.get('value'))

        qr_id = data.get('qr_id')

        if BundleInspectionEntry.objects.filter(
            qr_id=qr_id,
            tenant_id=tenant_id
        ).exists():

            return api_response(
                'false',
                1,
                'Already inspected',
                '',
                {},
                ''
            )

        with transaction.atomic():

            inspection = BundleInspectionEntry.objects.create(
                qr_id=qr_id,
                remarks=data.get('remarks'),
                tenant_id=tenant_id,
                created_by='admin',
                updated_by='admin'
            )

            defects = data.get('defects', [])

            for d in defects:

                BundleInspectionDefect.objects.create(
                    inspection=inspection,
                    defect_id=d.get('defect_id'),
                    count=d.get('count', 0),
                    tenant_id=tenant_id,
                    image=None
                )

        return api_response(
            'true',
            0,
            'Saved successfully',
            '',
            {},
            ''
        )

    except Exception as e:

        return api_response(
            'false',
            1,
            str(e),
            '',
            {},
            ''
        )


class CuttingInsepctionDetailAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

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
                        det.bundle_no,
                        det.bundle_wt,

                        entry.id AS inspection_id,
                        entry.act_width,
                        entry.gsm,
                        entry.length,
                        entry.short_qty,
                        entry.status,

                        COALESCE(SUM(def.count), 0) AS total_defect_points,

                        CASE 
                            WHEN entry.length > 0 
                            THEN ROUND((SUM(def.count) * 100.0 / entry.length), 2)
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

                    LEFT JOIN bundle_inspection_entry entry 
                        ON entry.qr_id = det.id
                        AND entry.tenant_id = %s

                    LEFT JOIN bundle_inspection_defect def 
                        ON def.inspection_id = entry.id
                        AND def.tenant_id = %s

                    LEFT JOIN mes_defect_mas dm
                        ON dm.id = def.defect_id
                        AND dm.tenant_id = %s

                    WHERE mas.id = %s
                    AND mas.tenant_id = %s
                    AND det.tenant_id = %s
                    AND entry.id IS NOT NULL

                    GROUP BY                    
                        det.id,
                        det.bundle_no,
                        det.bundle_wt,
                        entry.id,
                        entry.act_width,
                        entry.gsm,
                        entry.length,
                        entry.short_qty,
                        entry.status

                    ORDER BY det.id DESC
                """

                cursor.execute(query, [
                    tenant_id,
                    tenant_id,
                    tenant_id,
                    grn_id,
                    tenant_id,
                    tenant_id
                ])

                bundle_columns = [
                    col[0]
                    for col in cursor.description
                ]

                bundle_rows = cursor.fetchall()

                bundle_data = []

                for row in bundle_rows:

                    row_dict = dict(zip(bundle_columns, row))

                    if row_dict.get("defect_details"):

                        try:
                            row_dict["defect_details"] = json.loads(
                                row_dict["defect_details"]
                            )

                        except:
                            row_dict["defect_details"] = []

                    else:
                        row_dict["defect_details"] = []

                    bundle_data.append(row_dict)

                mas_query = """
                    SELECT * 
                    FROM mes_fab_grn_mas 
                    WHERE id = %s
                    AND tenant_id = %s
                """

                cursor.execute(
                    mas_query,
                    [grn_id, tenant_id]
                )

                mas_columns = [
                    col[0]
                    for col in cursor.description
                ]

                mas_rows = cursor.fetchall()

                mas_data = [
                    dict(zip(mas_columns, row))
                    for row in mas_rows
                ]

            return JsonResponse({
                "status": True,
                "data": bundle_data,
                "mas_data": mas_data[0] if mas_data else {}
            })

        except Exception as e:

            return JsonResponse({
                "status": False,
                "message": str(e)
            })