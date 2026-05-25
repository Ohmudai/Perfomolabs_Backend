from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from apps.client_user.models.planner.pl_sample_cost import PlSamplePcCostEntry
from apps.client_user.serializers.planner.pl_sample_cost import PlSamplePcCostEntrySerializer
import json


class PlSampleCostEntryAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error
        
        raw = request.data.get('value') or request.body
        if isinstance(raw, (str, bytes)):
            data = json.loads(raw)
        else:
            data = raw

      
        entry_type = data.get('type')
        date = data.get('date')

        if entry_type == 'pcs_rate':
            rows = data.get('sample_cc_list', [])

            for row in rows:
                row['date'] = date
                row['type'] = entry_type

                PlSamplePcCostEntry.objects.update_or_create(
                    date=row['date'],
                    tailor_id=row['tailor_id'],
                    style_no=row['style_no'],
                    defaults={
                        **row,
                        'tenant_id': tenant_id,
                        'updated_time': timezone.now(),
                        'created_time': timezone.now(),
                    }
                )

            removed = data.get('removed_sample_cc_list', [])
            if removed:
                PlSamplePcCostEntry.objects.filter(
                    id__in=removed,
                    tenant_id=tenant_id
                ).delete()

        elif entry_type == 'company_shift':
            rows = data.get('sample_cc_list_company', [])

            for row in rows:
                row['date'] = date
                row['type'] = entry_type

                PlSamplePcCostEntry.objects.update_or_create(
                    date=row['date'],
                    type=row['type'],
                    defaults={
                        **row,
                        'tenant_id': tenant_id,
                        'updated_time': timezone.now(),
                        'created_time': timezone.now(),
                    }
                )

        return api_response(
            'true',
            0,
            'success',
            'Sample Cost Entry Saved',
            data,
            ''
        )

from django.db.models.functions import ExtractMonth
from rest_framework.pagination import PageNumberPagination


class PlSampleCostEntryListAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = (
            PlSamplePcCostEntry.objects
            .filter(tenant_id=tenant_id)
            .values('date')
            .distinct()
            .order_by('-date')
        )

        month = request.data.get('month')
        if month:
            queryset = queryset.filter(date__month=month.split('-')[1])

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 30)

        result_page = paginator.paginate_queryset(queryset, request)

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            result_page,
            '',
            200
        )
    
class PlSampleCostEntryDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, date):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        pcs_rate = PlSamplePcCostEntry.objects.filter(
            tenant_id=tenant_id,
            date=date,
            type='pcs_rate'
        )

        company_shift = PlSamplePcCostEntry.objects.filter(
            tenant_id=tenant_id,
            date=date,
            type='company_shift'
        )

        pcs_serializer = PlSamplePcCostEntrySerializer(
            pcs_rate, many=True
        )

        company_serializer = PlSamplePcCostEntrySerializer(
            company_shift, many=True
        )

        data = {
            'sample_cc_list':
                pcs_serializer.data or [{'amount': 0}],
            'sample_cc_list_company':
                company_serializer.data or [{'man_power': 0}],
        }

        return api_response(
            'true',
            0,
            'success',
            '',
            data,
            ''
        )

class PlSampleCostEntryViewAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, date):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = (
            PlSamplePcCostEntry.objects
            .filter(
                tenant_id=tenant_id,
                date=date
            )
            .order_by('id')
        )

        serializer = PlSamplePcCostEntrySerializer(
            queryset,
            many=True
        )

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            ''
        )