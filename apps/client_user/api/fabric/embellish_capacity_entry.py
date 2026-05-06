from django.db import connection, transaction
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas
from apps.client_user.models.fabric.emblish_capacity_entry import MesEmblishCapacityEntry
from apps.client_user.models.fabric.emblish_capacity_entry_det import MesEmblishCapacityEntryDet
from core.services.api_response import api_response
from django.http import JsonResponse
from core.mixins.user_mixin import UserMixin

import json


# =====================================================
# 1. GET EMBELLISHMENT MASTER LIST
# =====================================================
class GetEmblishMasterListAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):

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

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        em.id AS emblish_mas_id,
                        em.name,
                        em.uom_id,
                        um.name AS uom
                    FROM embellishment_mas em
                    LEFT JOIN uom_mas um
                        ON um.id = em.uom_id
                    WHERE em.status = 1
                    AND em.tenant_id = %s
                """, [tenant_id])

                cols = [c[0] for c in cursor.description]

                data = [
                    dict(zip(cols, row))
                    for row in cursor.fetchall()
                ]

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:

            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 2. ADD / UPDATE EMBELLISHMENT CAPACITY ENTRY
# =====================================================
class AddEmblishCapacityEntryAPI(APIView, UserMixin):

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

            data = json.loads(request.data.get('value'))

            emblish_list = data.get('emblish_list', [])

            save_id = data.get('id') or None

            with connection.cursor() as cursor:

                if save_id:

                    cursor.execute("""
                        UPDATE emblish_capacity_entry
                        SET working_days = %s,
                            month = %s,
                            updated_time = NOW()
                        WHERE id = %s
                        AND tenant_id = %s
                    """, [
                        data.get('working_days'),
                        data.get('month'),
                        save_id,
                        tenant_id
                    ])

                    capacity_entry_id = save_id

                else:

                    cursor.execute("""
                        INSERT INTO emblish_capacity_entry (
                            working_days,
                            month,
                            tenant_id,
                            created_time,
                            updated_time
                        )
                        VALUES (%s, %s, %s, NOW(), NOW())
                    """, [
                        data.get('working_days'),
                        data.get('month'),
                        tenant_id
                    ])

                    capacity_entry_id = cursor.lastrowid

                for line in emblish_list:

                    line_id = line.get('id') or None

                    if line_id:

                        cursor.execute("""
                            UPDATE emblish_capacity_entry_det
                            SET emblish_mas_id = %s,
                                pd_capacity = %s,
                                month_capacity = %s,
                                updated_time = NOW()
                            WHERE id = %s
                            AND tenant_id = %s
                        """, [
                            line.get('emblish_mas_id'),
                            line.get('pd_capacity', 0),
                            line.get('month_capacity', 0),
                            line_id,
                            tenant_id
                        ])

                    else:

                        cursor.execute("""
                            INSERT INTO emblish_capacity_entry_det (
                                capacity_entry_id,
                                emblish_mas_id,
                                pd_capacity,
                                month_capacity,
                                tenant_id,
                                created_time,
                                updated_time
                            )
                            VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                        """, [
                            capacity_entry_id,
                            line.get('emblish_mas_id'),
                            line.get('pd_capacity', 0),
                            line.get('month_capacity', 0),
                            tenant_id
                        ])

            msg = (
                'Emblishment Capacity Updated'
                if save_id
                else 'Emblishment Capacity Saved'
            )

            return JsonResponse({
                'status': 'success',
                'id': capacity_entry_id,
                'message': msg
            })

        except Exception as e:

            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })


# =====================================================
# 3. LIST EMBELLISHMENT CAPACITY ENTRIES
# =====================================================
class ListEmblishCapacityEntryAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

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

            try:
                page = int(request.data.get('page', 1))
                page_size = int(request.data.get('page_size', 10))
            except (ValueError, TypeError):
                page, page_size = 1, 10

            offset = (page - 1) * page_size

            month = request.data.get('month')

            where_clause = "WHERE tenant_id = %s"

            params = [tenant_id]

            if month and month not in ('', 'null'):

                where_clause += " AND month = %s"

                params.append(month)

            with connection.cursor() as cursor:

                cursor.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM emblish_capacity_entry
                    {where_clause}
                    """,
                    params
                )

                total_count = cursor.fetchone()[0]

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

                rows = [
                    dict(zip(columns, row))
                    for row in cursor.fetchall()
                ]

            for row in rows:
                for key, val in row.items():
                    if hasattr(val, 'isoformat'):
                        row[key] = str(val)

            return api_response(
                'true',
                0,
                'success',
                'Embellishment Capacity fetched successfully',
                {
                    'data': rows,
                    'rowCount': total_count,
                },
                {
                    'total': total_count,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (
                        total_count + page_size - 1
                    ) // page_size,
                }
            )

        except Exception as e:

            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )


# =====================================================
# 4. GET EMBELLISHMENT CAPACITY ENTRY
# =====================================================
class GetEmblishCapacityEntryAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):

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

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT *
                    FROM emblish_capacity_entry
                    WHERE id = %s
                    AND tenant_id = %s
                """, [pk, tenant_id])

                cols = [c[0] for c in cursor.description]

                row = cursor.fetchone()

                if not row:

                    return api_response(
                        'false',
                        1,
                        'error',
                        'Entry not found',
                        '',
                        ''
                    )

                data = dict(zip(cols, row))

                for k, v in data.items():
                    if hasattr(v, 'isoformat'):
                        data[k] = str(v)

                cursor.execute("""
                    SELECT
                        em.id AS emblish_mas_id,
                        x.id,
                        x.capacity_entry_id,
                        COALESCE(x.pd_capacity, 0) AS pd_capacity,
                        COALESCE(x.month_capacity, 0) AS month_capacity,
                        COALESCE(x.allotted_capacity, 0) AS allotted_capacity,
                        COALESCE(x.bal_capacity, 0) AS bal_capacity,
                        em.name,
                        um.name AS uom
                    FROM embellishment_mas em

                    LEFT JOIN (
                        SELECT *
                        FROM emblish_capacity_entry_det
                        WHERE capacity_entry_id = %s
                        AND tenant_id = %s
                    ) x
                        ON em.id = x.emblish_mas_id

                    LEFT JOIN uom_mas um
                        ON um.id = em.uom_id

                    WHERE em.status = 1
                    AND em.tenant_id = %s
                """, [pk, tenant_id, tenant_id])

                det_cols = [c[0] for c in cursor.description]

                data['emblish_list'] = [
                    dict(zip(det_cols, r))
                    for r in cursor.fetchall()
                ]

            return api_response(
                'false',
                0,
                '',
                '',
                data,
                ''
            )

        except Exception as e:

            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                ''
            )