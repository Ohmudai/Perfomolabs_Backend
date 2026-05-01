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

import json


# =====================================================
# 1. CAPACITY ENTRY LIST API
# =====================================================
class CapacityEntryListAPI(APIView):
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

            with connection.cursor() as cursor:

                # total count
                cursor.execute("SELECT COUNT(*) FROM tr_capacity_entry")
                total_count = cursor.fetchone()[0]

                # paginated data with SQL LIMIT/OFFSET
                cursor.execute("""
                    SELECT
                        ce.*,
                        c.name AS cmp_name
                    FROM tr_capacity_entry ce
                    LEFT JOIN company_mas c ON c.id = ce.cmp_id
                    ORDER BY ce.id DESC
                    LIMIT %s OFFSET %s
                """, [page_size, offset])

                columns = [col[0] for col in cursor.description]
                rows    = [dict(zip(columns, row)) for row in cursor.fetchall()]

            # serialize date/datetime fields
            for row in rows:
                for key, val in row.items():
                    if hasattr(val, 'isoformat'):
                        row[key] = str(val)

            return api_response(
                'true', 0, 'success',
                'Capacity Entries fetched successfully',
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
            print(traceback.format_exc())   # prints full error to Django console
            return api_response('false', 1, 'error', str(e), '', '')

# =====================================================
# 2. CAPACITY ENTRY DETAIL (edit-load) API
# =====================================================
class CapacityEntryDetailAPI(APIView):
    """
    GET  — load a single capacity entry by PK
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        ce.*,
                        c.name AS company_name
                    FROM tr_capacity_entry ce
                    LEFT JOIN company_mas c ON c.id = ce.cmp_id
                    WHERE ce.id = %s
                """, [pk])

                cols = [c[0] for c in cursor.description]
                row  = cursor.fetchone()

                if not row:
                    return api_response('false', 1, 'error', 'Capacity Entry not found', '', '')

                record = dict(zip(cols, row))
                for key, val in record.items():
                    if hasattr(val, 'isoformat'):
                        record[key] = str(val)

            return api_response(
                'true', 0, 'success',
                'Capacity Entry retrieved successfully',
                record, ''
            )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 3. CAPACITY ENTRY CREATE (SAVE) API
# =====================================================
class CapacityEntryCreateAPI(APIView):
    """
    POST — create a new capacity entry
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = json.loads(request.data.get('value')) \
                   if request.data.get('value') else request.data

            # validate company
            cmp_id = data.get('cmp_id') or data.get('cmp')
            if not cmp_id or not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response('false', 1, 'error', 'Company not found', '', '')

            serializer = CapacityEntrySerializer(data=data)

            if serializer.is_valid():
                instance = serializer.save()

                return api_response(
                    'true', 0, 'success',
                    'Capacity Entry created successfully',
                    serializer.data, ''
                )
            else:
                return api_response(
                    'false', 1, 'error',
                    'Validation error',
                    serializer.errors, ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 4. CAPACITY ENTRY UPDATE API
# =====================================================
class CapacityEntryUpdateAPI(APIView):
    """
    PUT — update an existing capacity entry
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def put(self, request, pk):
        try:
            # fetch existing record
            try:
                instance = CapacityEntry.objects.get(pk=pk)
            except CapacityEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Capacity Entry not found', '', '')

            data = json.loads(request.data.get('value')) \
                   if request.data.get('value') else request.data

            # validate company if provided
            cmp_id = data.get('cmp_id') or data.get('cmp')
            if cmp_id and not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response('false', 1, 'error', 'Company not found', '', '')

            serializer = CapacityEntrySerializer(instance, data=data, partial=True)

            if serializer.is_valid():
                serializer.save(updated_time=timezone.now())

                return api_response(
                    'true', 0, 'success',
                    'Capacity Entry updated successfully',
                    serializer.data, ''
                )
            else:
                return api_response(
                    'false', 1, 'error',
                    'Validation error',
                    serializer.errors, ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 5. CAPACITY ENTRY DELETE API
# =====================================================
class CapacityEntryDeleteAPI(APIView):
    """
    DELETE — remove a capacity entry by PK
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk):
        try:
            try:
                instance = CapacityEntry.objects.get(pk=pk)
            except CapacityEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Capacity Entry not found', '', '')

            instance.delete()

            return api_response(
                'true', 0, 'success',
                'Capacity Entry deleted successfully',
                '', ''
            )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')


# =====================================================
# 6. CAPACITY ENTRY DROPDOWN (SB) API
# =====================================================
class getCapacityEntrySB(APIView):
    """
    POST — dropdown/searchbar for capacity entries
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, cmp_id='', entry_id=''):

        if entry_id:
            query = """
                SELECT id AS value, id AS name
                FROM tr_capacity_entry
                WHERE id = %s
            """
            data = RawQueryService.fetch_all(query, [entry_id])
        else:
            query = """
                SELECT id AS value, id AS name
                FROM tr_capacity_entry
                WHERE cmp_id = %s
                ORDER BY id DESC
            """
            data = RawQueryService.fetch_all(query, [cmp_id])

        return api_response('true', 0, 'success', '', data, '', 200)

# =====================================================
# 7. GET OR INIT BY CMP + MONTH
# =====================================================
class CapacityEntryByCompanyMonthAPI(APIView):
    """
    POST — check if a capacity entry exists for cmp + month.
    Returns existing record (edit mode) or null (create mode).
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            cmp_id = request.data.get('cmp')
            month  = request.data.get('month')

            if not cmp_id or not month:
                return api_response('false', 1, 'error', 'cmp and month are required', '', '')

            try:
                instance = CapacityEntry.objects.get(cmp=cmp_id, month=month)
                serializer = CapacityEntrySerializer(instance)
                return api_response(
                    'true', 0, 'success',
                    'existing',          # frontend uses this to detect edit mode
                    serializer.data, ''
                )
            except CapacityEntry.DoesNotExist:
                return api_response(
                    'true', 0, 'success',
                    'new',               # frontend uses this to detect create mode
                    None, ''
                )

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')