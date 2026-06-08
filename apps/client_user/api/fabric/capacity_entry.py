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
from django.db.models import F, Q

import json


# =====================================================
# 1. CAPACITY ENTRY LIST API
# =====================================================
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.db.models import F

class CapacityEntryListAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:

            try:
                page = int(request.data.get('page', 1))
                page_size = int(request.data.get('page_size', 10))
            except (ValueError, TypeError):
                page = 1
                page_size = 10

            offset = (page - 1) * page_size

            queryset = CapacityEntry.objects.filter(
                tenant_id=tenant_id
            ).annotate(
                cmp_name=F('cmp__name')
            ).order_by('-id')

            total_count = queryset.count()

            rows = list(
                queryset.values(
                    *[
                        field.name
                        for field in CapacityEntry._meta.fields
                        if field.name != 'cmp'
                    ],
                    'cmp_id',
                    'cmp_name'
                )[offset:offset + page_size]
            )

            return api_response(
                'false',
                0,
                'success',
                '',
                {
                    'data': rows,
                    'rowCount': total_count
                },
                {
                    'total': total_count,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total_count + page_size - 1) // page_size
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
# 2. CAPACITY ENTRY DETAIL API
# =====================================================
class CapacityEntryDetailAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:

            try:
                record = CapacityEntry.objects.filter(
                    id=pk,
                    tenant_id=tenant_id
                ).annotate(
                    company_name=F('cmp__name')
                ).values(
                    *[
                        field.name
                        for field in CapacityEntry._meta.fields
                        if field.name != 'cmp'
                    ],
                    'cmp_id',
                    'company_name'
                ).first()

                if not record:
                    return api_response(
                        'false',
                        1,
                        'error',
                        'Capacity Entry not found',
                        '',
                        ''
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

            return api_response(
                'true',
                0,
                'success',
                'Capacity Entry retrieved successfully',
                record,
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
# 3. CAPACITY ENTRY CREATE API
# =====================================================
class CapacityEntryCreateAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:

            data = json.loads(request.data.get('value')) \
                if request.data.get('value') else request.data

            cmp_id = data.get('cmp_id') or data.get('cmp')

            if not cmp_id or not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response('false', 1, 'error', 'Company not found', '', '')

            data['tenant_id'] = tenant_id

            serializer = CapacityEntrySerializer(data=data)

            if serializer.is_valid():
                serializer.save(tenant_id=tenant_id)
                return api_response('true', 0, 'success', 'Capacity Entry created successfully', serializer.data, '')
            else:
                return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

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
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:

            try:
                instance = CapacityEntry.objects.get(pk=pk, tenant_id=tenant_id)
            except CapacityEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Capacity Entry not found', '', '')

            data = json.loads(request.data.get('value')) \
                if request.data.get('value') else request.data

            cmp_id = data.get('cmp_id') or data.get('cmp')

            if cmp_id and not CompanyMas.objects.filter(id=cmp_id).exists():
                return api_response('false', 1, 'error', 'Company not found', '', '')

            serializer = CapacityEntrySerializer(instance, data=data, partial=True)

            if serializer.is_valid():
                serializer.save(updated_time=timezone.now(), tenant_id=tenant_id)
                return api_response('true', 0, 'success', 'Capacity Entry updated successfully', serializer.data, '')
            else:
                return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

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
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:

            try:
                instance = CapacityEntry.objects.get(pk=pk, tenant_id=tenant_id)
            except CapacityEntry.DoesNotExist:
                return api_response('false', 1, 'error', 'Capacity Entry not found', '', '')

            instance.delete()

            return api_response('true', 0, 'success', 'Capacity Entry deleted successfully', '', '')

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
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        if entry_id:
            data = CapacityEntry.objects.filter(
                id=entry_id,
                tenant_id=tenant_id
            ).annotate(value=F('id')).values('id', 'value')
        else:
            data = CapacityEntry.objects.filter(
                cmp_id=cmp_id,
                tenant_id=tenant_id
            ).annotate(value=F('id')).values('id', 'value')

        return api_response('true', 0, 'success', '', list(data), '', 200)


# =====================================================
# 7. GET OR INIT BY CMP + MONTH
# =====================================================
class CapacityEntryByCompanyMonthAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:

            cmp_id = request.data.get('cmp')
            month = request.data.get('month')

            if not cmp_id or not month:
                return api_response('false', 1, 'error', 'cmp and month are required', '', '')

            try:
                instance = CapacityEntry.objects.get(
                    cmp=cmp_id,
                    month=month,
                    tenant_id=tenant_id
                )
                serializer = CapacityEntrySerializer(instance)
                return api_response('true', 0, 'success', 'existing', serializer.data, '')

            except CapacityEntry.DoesNotExist:
                return api_response('false', 0, 'success', 'new', None, '')

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')