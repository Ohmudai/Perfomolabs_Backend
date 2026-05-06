from django.db import connection, transaction
from django.http import JsonResponse
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.client_user.models.fabric.capacity_entry import CapacityEntry
from apps.client_user.serializers.fabric.capacity_entry_serializer import CapacityEntrySerializer
from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.services.raw_query_service import RawQueryService
from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin

import json


# =====================================================
# 1. CAPACITY ENTRY LIST API
# =====================================================
class CapacityEntryListAPI(APIView, UserMixin):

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

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM tr_capacity_entry
                    WHERE tenant_id = %s
                """, [tenant_id])

                total_count = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT
                        ce.*,
                        c.name AS cmp_name
                    FROM tr_capacity_entry ce
                    LEFT JOIN company_mas c
                        ON c.id = ce.cmp_id
                    WHERE ce.tenant_id = %s
                    ORDER BY ce.id DESC
                    LIMIT %s OFFSET %s
                """, [tenant_id, page_size, offset])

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
                'Capacity Entries fetched successfully',
                {
                    'data': rows,
                    'rowCount': total_count,
                },
                {
                    'total': total_count,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total_count + page_size - 1) // page_size,
                }
            )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 2. CAPACITY ENTRY DETAIL API
# =====================================================
class CapacityEntryDetailAPI(APIView, UserMixin):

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
                    SELECT
                        ce.*,
                        c.name AS company_name
                    FROM tr_capacity_entry ce
                    LEFT JOIN company_mas c
                        ON c.id = ce.cmp_id
                    WHERE ce.id = %s
                    AND ce.tenant_id = %s
                """, [pk, tenant_id])

                cols = [c[0] for c in cursor.description]

                row = cursor.fetchone()

                if not row:
                    return api_response(
                        'false',
                        1,
                        'error',
                        'Capacity Entry not found',
                        '',
                        ''
                    )

                record = dict(zip(cols, row))

                for key, val in record.items():
                    if hasattr(val, 'isoformat'):
                        record[key] = str(val)

            return api_response(
                'true',
                0,
                'success',
                'Capacity Entry retrieved successfully',
                record,
                ''
            )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 3. CAPACITY ENTRY CREATE API
# =====================================================
class CapacityEntryCreateAPI(APIView, UserMixin):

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

            data = json.loads(request.data.get('value')) \
                if request.data.get('value') else request.data

            cmp_id = data.get('cmp_id') or data.get('cmp')

            if not cmp_id or not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response(
                    'false',
                    1,
                    'error',
                    'Company not found',
                    '',
                    ''
                )

            data['tenant_id'] = tenant_id

            serializer = CapacityEntrySerializer(data=data)

            if serializer.is_valid():

                serializer.save(
                    tenant_id=tenant_id
                )

                return api_response(
                    'true',
                    0,
                    'success',
                    'Capacity Entry created successfully',
                    serializer.data,
                    ''
                )

            else:

                return api_response(
                    'false',
                    1,
                    'error',
                    'Validation error',
                    serializer.errors,
                    ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 4. CAPACITY ENTRY UPDATE API
# =====================================================
class CapacityEntryUpdateAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def put(self, request, pk):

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
                instance = CapacityEntry.objects.get(
                    pk=pk,
                    tenant_id=tenant_id
                )

            except CapacityEntry.DoesNotExist:
                return api_response(
                    'false',
                    1,
                    'error',
                    'Capacity Entry not found',
                    '',
                    ''
                )

            data = json.loads(request.data.get('value')) \
                if request.data.get('value') else request.data

            cmp_id = data.get('cmp_id') or data.get('cmp')

            if cmp_id and not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response(
                    'false',
                    1,
                    'error',
                    'Company not found',
                    '',
                    ''
                )

            serializer = CapacityEntrySerializer(
                instance,
                data=data,
                partial=True
            )

            if serializer.is_valid():

                serializer.save(
                    updated_time=timezone.now(),
                    tenant_id=tenant_id
                )

                return api_response(
                    'true',
                    0,
                    'success',
                    'Capacity Entry updated successfully',
                    serializer.data,
                    ''
                )

            else:

                return api_response(
                    'false',
                    1,
                    'error',
                    'Validation error',
                    serializer.errors,
                    ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 5. CAPACITY ENTRY DELETE API
# =====================================================
class CapacityEntryDeleteAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk):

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
                instance = CapacityEntry.objects.get(
                    pk=pk,
                    tenant_id=tenant_id
                )

            except CapacityEntry.DoesNotExist:
                return api_response(
                    'false',
                    1,
                    'error',
                    'Capacity Entry not found',
                    '',
                    ''
                )

            instance.delete()

            return api_response(
                'true',
                0,
                'success',
                'Capacity Entry deleted successfully',
                '',
                ''
            )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 6. CAPACITY ENTRY DROPDOWN API
# =====================================================
class getCapacityEntrySB(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, cmp_id='', entry_id=''):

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

        if entry_id:

            query = """
                SELECT
                    id AS value,
                    id AS name
                FROM tr_capacity_entry
                WHERE id = %s
                AND tenant_id = %s
            """

            data = RawQueryService.fetch_all(
                query,
                [entry_id, tenant_id]
            )

        else:

            query = """
                SELECT
                    id AS value,
                    id AS name
                FROM tr_capacity_entry
                WHERE cmp_id = %s
                AND tenant_id = %s
                ORDER BY id DESC
            """

            data = RawQueryService.fetch_all(
                query,
                [cmp_id, tenant_id]
            )

        return api_response(
            'true',
            0,
            'success',
            '',
            data,
            '',
            200
        )


# =====================================================
# 7. GET OR INIT BY CMP + MONTH
# =====================================================
class CapacityEntryByCompanyMonthAPI(APIView, UserMixin):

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

            cmp_id = request.data.get('cmp')
            month = request.data.get('month')

            if not cmp_id or not month:
                return api_response(
                    'false',
                    1,
                    'error',
                    'cmp and month are required',
                    '',
                    ''
                )

            try:

                instance = CapacityEntry.objects.get(
                    cmp=cmp_id,
                    month=month,
                    tenant_id=tenant_id
                )

                serializer = CapacityEntrySerializer(instance)

                return api_response(
                    'true',
                    0,
                    'success',
                    'existing',
                    serializer.data,
                    ''
                )

            except CapacityEntry.DoesNotExist:

                return api_response(
                    'true',
                    0,
                    'success',
                    'new',
                    None,
                    ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')