from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.client_user.models.fabric.defect_mas import MesDefectMas
from django.db import connection
from core.services.api_response import api_response
from apps.client_user.models.fabric.roll_inspection_entry import (
    RollInspectionEntry,
    RollInspectionEntryMas
)
from apps.client_user.models.fabric.roll_inspection_defect import RollInspectionDefect
from django.db import transaction
from django.http import JsonResponse
import json
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from apps.client_user.services.raw_query_service import RawQueryService
from rest_framework import status
from core.services.auth_service import AuthService
from django.shortcuts import get_object_or_404
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_mas_serializer import MesFabricGrnMasSerializer
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer
from core.mixins.user_mixin import UserMixin
import traceback


@api_view(['GET'])
def get_inspection_init(request, qr_id):

    tenant_id = request.tenant.id

    if RollInspectionEntry.objects.filter(
        qr_id=qr_id,
        tenant_id=tenant_id
    ).exists():

        return api_response(
            'true',
            1,
            'error',
            'Already inspected',
            {},
            ''
        )

    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT 
                d.id as roll_id,
                d.roll_no,
                d.roll_wt,

                m.id as grn_id,
                m.lot_no,

                fm.name as fab_name,
                ft.name as fab_type,
                cm.name as fab_color,

                m.fab_width,
                m.grn_party,

                d.fab_grn_id as fab_grn_id,
                m.id as fab_grn_id

            FROM mes_fab_grn_det d

            JOIN mes_fab_grn_mas m
                ON d.fab_grn_id = m.id

            LEFT JOIN mes_fabric_mas fm
                ON m.fab_id = fm.id

            LEFT JOIN mes_fabric_type ft
                ON m.fab_type_id = ft.id

            LEFT JOIN color_mas cm
                ON m.fab_color_id = cm.id

            WHERE d.id = %s
            AND d.tenant_id = %s
            AND m.tenant_id = %s
        """, [
            qr_id,
            tenant_id,
            tenant_id
        ])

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

    roll_data = {
        "roll_id": row[0],
        "roll_no": row[1],
        "roll_wt": row[2],
        "grn_id": row[3],
        "lot_no": row[4],
        "fab_name": row[5],
        "fab_type": row[6],
        "fab_color": row[7],
        "fab_width": row[8],
        "grn_party": row[9],
        "fab_grn_id": row[10],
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
        "roll": roll_data,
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
def save_inspection(request):

    tenant_id = request.tenant.id

    try:

        data = json.loads(request.data.get('value'))

        qr_id = data.get('qr_id')

        if RollInspectionEntry.objects.filter(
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

            inspection = RollInspectionEntry.objects.create(
                qr_id=qr_id,
                required_width=data.get('requiredWidth'),
                act_width=data.get('actWidth'),
                shade=data.get('shade'),
                gsm=data.get('gsm'),
                rejected_qty=data.get('rejected_qty'),
                actual_qty=float(data.get('actual_qty') or 0),
                length=round(
                    float(data.get('actual_qty') or 0) * 1.09361,
                    2
                ),
                short_qty=data.get('shortQty'),
                tenant_id=tenant_id,
                created_by='admin',
                updated_by='admin'
            )

            defects = data.get('defects', [])

            total_defect_count = 0

            for d in defects:

                count = d.get('count', 0)

                total_defect_count += count

                RollInspectionDefect.objects.create(
                    inspection=inspection,
                    defect_id=d.get('defect_id'),
                    count=count,
                    tenant_id=tenant_id,
                    image=None
                )

            length = float(inspection.length or 0)

            act_width = float(inspection.act_width or 0)

            if length > 0 and act_width > 0:

                points = round(
                    (
                        total_defect_count / length
                    ) * (
                        36 / act_width
                    ) * 100,
                    2
                )

            else:

                points = 0

            if points <= 15:
                grade = "A"
            elif points <= 25:
                grade = "B"
            elif points <= 40:
                grade = "C"
            else:
                grade = "D"

            final_status = (
                "Accepted"
                if points <= 28
                else "Rejected"
            )

            inspection.points = points
            inspection.grade = grade
            inspection.final_status = final_status
            inspection.save()

            fab_grn_det_id = inspection.qr_id

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT fab_grn_id
                    FROM mes_fab_grn_det
                    WHERE id = %s
                    AND tenant_id = %s
                """, [
                    fab_grn_det_id,
                    tenant_id
                ])

                result = cursor.fetchone()

            if not result:

                return api_response(
                    'false',
                    1,
                    'Invalid QR ID',
                    '',
                    {},
                    ''
                )

            fab_grn_id = result[0]

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        COALESCE(SUM(def.count), 0),
                        COALESCE(SUM(entry.length), 0),
                        AVG(entry.act_width),
                        COUNT(DISTINCT entry.id)

                    FROM mes_fab_grn_mas mas

                    LEFT JOIN mes_fab_grn_det det
                        ON det.fab_grn_id = mas.id

                    LEFT JOIN roll_inspection_entry entry
                        ON entry.qr_id = det.id
                        AND entry.tenant_id = %s

                    LEFT JOIN roll_inspection_defect def
                        ON def.inspection_id = entry.id
                        AND def.tenant_id = %s

                    WHERE mas.id = %s
                    AND mas.tenant_id = %s
                    AND det.tenant_id = %s
                    AND entry.id IS NOT NULL
                """, [
                    tenant_id,
                    tenant_id,
                    fab_grn_id,
                    tenant_id,
                    tenant_id
                ])

                row = cursor.fetchone()

            total_defects = float(row[0] or 0)

            total_length = float(row[1] or 0)

            avg_width = float(row[2] or 0)

            ins_roll = int(row[3] or 0)

            if total_length > 0 and avg_width > 0:

                total_points = round(
                    (
                        total_defects / total_length
                    ) * (
                        36 / avg_width
                    ) * 100,
                    2
                )

            else:

                total_points = 0

            if total_points <= 15:
                total_grade = "A"
            elif total_points <= 25:
                total_grade = "B"
            elif total_points <= 40:
                total_grade = "C"
            else:
                total_grade = "D"

            total_status = (
                "Accepted"
                if total_points <= 28
                else "Rejected"
            )

            rec_roll = MesFabricGrnMas.objects.get(
                id=fab_grn_id,
                tenant_id=tenant_id
            ).no_of_rolls

            det_ids = MesFabricGrnDet.objects.filter(
                grn_id=fab_grn_id,
                tenant_id=tenant_id
            ).values_list(
                'id',
                flat=True
            )

            accepted_count = RollInspectionEntry.objects.filter(
                qr_id__in=det_ids,
                final_status="Accepted",
                tenant_id=tenant_id
            ).count()

            rejected_count = RollInspectionEntry.objects.filter(
                qr_id__in=det_ids,
                final_status="Rejected",
                tenant_id=tenant_id
            ).count()

            RollInspectionEntryMas.objects.update_or_create(
                fab_grn_id_id=fab_grn_id,
                tenant_id=tenant_id,
                defaults={
                    "total_defects": total_defects,
                    "total_length": total_length,
                    "points_per_100": total_points,
                    "act_width": avg_width,
                    "rec_roll": rec_roll,
                    "ins_roll": ins_roll,
                    "accepted_rolls": accepted_count,
                    "rejected_rolls": rejected_count,
                    "grade": total_grade,
                    "final_status": total_status,
                    "created_by": "admin",
                    "updated_by": "admin"
                }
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

        print(traceback.format_exc())

        return api_response(
            'false',
            1,
            str(e),
            '',
            {},
            ''
        )


class FabricInsepctionDetailAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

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
                        entry.shade,
                        entry.length,
                        entry.actual_qty,
                        entry.short_qty,
                        entry.status,

                        COALESCE(
                            SUM(def.count),
                            0
                        ) AS total_defect_points,

                        CASE
                            WHEN entry.length > 0
                            THEN ROUND(
                                (
                                    SUM(def.count)
                                    / entry.length
                                ) * (
                                    36 / entry.act_width
                                ) * 100,
                                2
                            )
                            ELSE 0
                        END AS points_per_100,

                        JSON_ARRAYAGG(
                            JSON_OBJECT(
                                'defect_name',
                                dm.name,
                                'points',
                                def.count
                            )
                        ) AS defect_details

                    FROM mes_fab_grn_mas mas

                    LEFT JOIN mes_fab_grn_det det
                        ON det.fab_grn_id = mas.id

                    LEFT JOIN roll_inspection_entry entry
                        ON entry.qr_id = det.id
                        AND entry.tenant_id = %s

                    LEFT JOIN roll_inspection_defect def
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
                        det.roll_no,
                        det.roll_wt,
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

                roll_columns = [
                    col[0]
                    for col in cursor.description
                ]

                roll_rows = cursor.fetchall()

                roll_data = []

                for row in roll_rows:

                    row_dict = dict(
                        zip(roll_columns, row)
                    )

                    if row_dict.get(
                        "defect_details"
                    ):

                        try:

                            row_dict[
                                "defect_details"
                            ] = json.loads(
                                row_dict[
                                    "defect_details"
                                ]
                            )

                        except:

                            row_dict[
                                "defect_details"
                            ] = []

                    else:

                        row_dict[
                            "defect_details"
                        ] = []

                    points = float(
                        row_dict.get(
                            "points_per_100"
                        ) or 0
                    )

                    if points <= 15:
                        grade = 'A'
                    elif points <= 25:
                        grade = 'B'
                    elif points <= 40:
                        grade = 'C'
                    else:
                        grade = 'D'

                    if points <= 28:
                        status = 'Accepted'
                    else:
                        status = 'Rejected'

                    row_dict["grade"] = grade
                    row_dict["final_status"] = status

                    roll_data.append(row_dict)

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

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        total_defects,
                        total_length,
                        points_per_100,
                        act_width,
                        rec_roll,
                        ins_roll,
                        accepted_rolls,
                        rejected_rolls,
                        grade,
                        final_status

                    FROM roll_inspection_entry_mas

                    WHERE fab_grn_id = %s
                    AND tenant_id = %s
                """, [
                    grn_id,
                    tenant_id
                ])

                summary_row = cursor.fetchone()

                if summary_row:

                    summary_columns = [
                        col[0]
                        for col in cursor.description
                    ]

                    summary_data = dict(
                        zip(
                            summary_columns,
                            summary_row
                        )
                    )

                else:

                    summary_data = {}

            return JsonResponse({
                "status": True,
                "data": roll_data,
                "mas_data": mas_data[0]
                if mas_data else {},
                "summary": summary_data
            })

        except Exception as e:

            print(traceback.format_exc())

            return JsonResponse({
                "status": False,
                "message": str(e)
            })

class getRackSB(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                rld.id AS value,
                rld.rack_name AS name,
                rld.capacity AS capacity_qty
            FROM mes_rack_line_details rld

            LEFT JOIN mes_rack_mas rm 
                ON rm.id = rld.rack_id

            WHERE rm.status = %s
            AND rm.tenant_id = %s
            AND rld.tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id, tenant_id]
        )

        return api_response(
            'false',
            '',
            'success',
            '',
            size_data,
            '',
            200
        )