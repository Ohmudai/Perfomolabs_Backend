from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django.utils import timezone
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas
from apps.client_user.models.Common.sizegroup import SizeGroupMas
from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.paginators.common.pagination import MasterPagination
import json
from apps.client_user.serializers.common.activity_mas_serializer import ActivitySerializer
from apps.client_user.serializers.common.responsibility_mas_serializer import ResponsibilitySerializer
from core.services.api_response import api_response
from core.services.auth_service import AuthService
from core.mixins.user_mixin import UserMixin
from django.shortcuts import get_object_or_404
from apps.client_user.services.raw_query_service import RawQueryService
from django.db.models import F, Q
from core.models.user.users import User


from apps.client_user.models.Common.gray_fabric_type import GrayFabricTypeMas
from apps.client_user.serializers.common.gray_fabric_type_serializer import GrayFabricTypeSerializer

from apps.client_user.models.Common.finish_fabric import FinishFabricMas
from apps.client_user.serializers.common.finish_fabric_serializer import FinishFabricSerializer

from apps.client_user.models.Common.fabric_type import FabricTypeMas
from apps.client_user.serializers.common.fabric_type_serializer import FabricTypeSerializer

from apps.client_user.models.Common import CurrencyMas
from apps.client_user.serializers.common.currency_serializer import CurrencySerializer

from apps.client_user.models.Common.order_style_no import OrderStyleNoMas
from apps.client_user.serializers.common.order_style_no_serializer import OrderStyleNoSerializer

from apps.client_user.models.Common.style_type import StyleTypeMas
from apps.client_user.serializers.common.style_type_serializer import StyleTypeSerializer

from apps.client_user.models.Common.season import SeasonMas
from apps.client_user.serializers.common.season_serializer import SeasonSerializer

from apps.client_user.models.Common.company_accounts import CompanyAccountsMas
from apps.client_user.serializers.common.company_accounts_serializer import CompanyAccountsSerializer

from apps.client_user.models.Common.buyer_style_no import BuyerStyleNoMas
from apps.client_user.serializers.common.buyer_style_no_serializer import BuyerStyleNoSerializer

from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from apps.client_user.serializers.common.marketing_manager_serializer import MarketingManagerSerializer

from apps.client_user.models.Common.merchandiser_mas import MerchantMas
from apps.client_user.serializers.common.merchandiser_serializer import MerchantMasSerializer

from apps.client_user.models.Common.buyer_dept import BuyerDeptMas
from apps.client_user.serializers.common.buyer_dept_serializer import BuyerDeptSerializer

from apps.client_user.models.Common.size import SizeMas
from apps.client_user.serializers.common.size_serializer import SizeSerializer

from apps.client_user.models.Common.tailor import TailorMas
from apps.client_user.serializers.common.tailor_serializer import TailorSerializer


## ─── Gray Fabric Type ──────────────────────────────────────────────────────────

class GetGrayFabricTypeList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = GrayFabricTypeMas.objects.filter(tenant_id=tenant_id)
        serializer = GrayFabricTypeSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class GrayFabricTypeMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if GrayFabricTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'GrayFabricType already exists', '', '')

        serializer = GrayFabricTypeSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'GrayFabricType Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class GrayFabricTypeMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(GrayFabricTypeMas, id=id, tenant_id=tenant_id)
        serializer = GrayFabricTypeSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(GrayFabricTypeMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if GrayFabricTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'GrayFabricType already exists', '', '')

        serializer = GrayFabricTypeSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getGrayFabricTypeSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')       

        size_data = GrayFabricTypeMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Finish Fabric ─────────────────────────────────────────────────────────────

class GetFinishFabricList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = FinishFabricMas.objects.filter(tenant_id=tenant_id)
        serializer = FinishFabricSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class FinishFabricMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if FinishFabricMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'FinishFabric already exists', '', '')

        serializer = FinishFabricSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'FinishFabric Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class FinishFabricMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(FinishFabricMas, id=id, tenant_id=tenant_id)
        serializer = FinishFabricSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(FinishFabricMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if FinishFabricMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'FinishFabric already exists', '', '')

        serializer = FinishFabricSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getFinishFabricSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        size_data = FinishFabricMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')


        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Fabric Type ───────────────────────────────────────────────────────────────

class GetFabricTypeList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = FabricTypeMas.objects.filter(tenant_id=tenant_id)
        serializer = FabricTypeSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class FabricTypeMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if FabricTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'FabricType already exists', '', '')

        serializer = FabricTypeSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'FabricType Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class FabricTypeMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(FabricTypeMas, id=id, tenant_id=tenant_id)
        serializer = FabricTypeSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(FabricTypeMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if FabricTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'FabricType already exists', '', '')

        serializer = FabricTypeSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getFabricTypeSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        size_data = FabricTypeMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Currency ──────────────────────────────────────────────────────────────────

class GetCurrencyList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = CurrencyMas.objects.filter(tenant_id=tenant_id)
        serializer = CurrencySerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class CurrencyMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if CurrencyMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Currency already exists', '', '')

        serializer = CurrencySerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Currency Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class CurrencyMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(CurrencyMas, id=id, tenant_id=tenant_id)
        serializer = CurrencySerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(CurrencyMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if CurrencyMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Currency already exists', '', '')

        serializer = CurrencySerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


import json
from datetime import datetime

class getCurrencySB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        currency_data = CurrencyMas.objects.filter(
            status=1,
            tenant_id=tenant_id
        ).annotate(
            value=F('id')
        ).values(
            'value',
            'name',
            'fin_year_rates'
        )

        # Current FY
        today = datetime.now()
        fy_start = today.year if today.month >= 4 else today.year - 1
        fy_label = f"{fy_start}-{str(fy_start + 1)[-2:]}"

        result = []

        for item in currency_data:
            current_rate = None
            rates = item.get("fin_year_rates")

            # JSON string -> Python list
            if isinstance(rates, str):
                try:
                    rates = json.loads(rates)
                except Exception:
                    rates = []

            if not rates:
                rates = []

            for rate_obj in rates:
                if isinstance(rate_obj, dict) and rate_obj.get("label") == fy_label:
                    current_rate = rate_obj.get("rate")
                    break

            result.append({
                "value": item["value"],
                "name": item["name"],
                "rate": current_rate
            })

        return api_response(
            'false',
            '',
            'success',
            '',
            result,
            '',
            200
        )


## ─── Order Style No ────────────────────────────────────────────────────────────

class GetOrderStyleNoList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = OrderStyleNoMas.objects.filter(tenant_id=tenant_id)
        serializer = OrderStyleNoSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class OrderStyleNoMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if OrderStyleNoMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'OrderStyleNo already exists', '', '')

        serializer = OrderStyleNoSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'OrderStyleNo Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class OrderStyleNoMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(OrderStyleNoMas, id=id, tenant_id=tenant_id)
        serializer = OrderStyleNoSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(OrderStyleNoMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if OrderStyleNoMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'OrderStyleNo already exists', '', '')

        serializer = OrderStyleNoSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getOrderStyleNoSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        # Read from query params (?style_id=) or POST body
        style_id = request.query_params.get('style_id') or request.data.get('style_id')

        if style_id:
            used_style_ids = CbrEntry.objects.filter(
                tenant_id=tenant_id
            ).values_list('style_id', flat=True)

            size_data = OrderStyleNoMas.objects.filter(
                status=1,
                tenant_id=tenant_id
            ).filter(
                Q(id=style_id) | ~Q(id__in=used_style_ids)
            ).annotate(
                value=F("id")
            ).values(
                "value",
                "name"
            )

        else:
            used_style_ids = CbrEntry.objects.filter(
                tenant_id=tenant_id
            ).values_list(
                "style_id", flat=True
            )

            size_data = OrderStyleNoMas.objects.filter(
                status=1,
                tenant_id=tenant_id
            ).exclude(
                id__in=used_style_ids
            ).annotate(
                value=F("id")
            ).values(
                "value",
                "name"
            )

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Style Type ────────────────────────────────────────────────────────────────

class GetStyleTypeList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = StyleTypeMas.objects.filter(tenant_id=tenant_id)
        serializer = StyleTypeSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class StyleTypeMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if StyleTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'StyleType already exists', '', '')

        serializer = StyleTypeSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'StyleType Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class StyleTypeMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(StyleTypeMas, id=id, tenant_id=tenant_id)
        serializer = StyleTypeSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(StyleTypeMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if StyleTypeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'StyleType already exists', '', '')

        serializer = StyleTypeSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getStyleTypeSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        size_data = StyleTypeMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Season ────────────────────────────────────────────────────────────────────

class GetSeasonList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = SeasonMas.objects.filter(tenant_id=tenant_id)
        serializer = SeasonSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class SeasonMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if SeasonMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Season already exists', '', '')

        serializer = SeasonSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Season Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class SeasonMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(SeasonMas, id=id, tenant_id=tenant_id)
        serializer = SeasonSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(SeasonMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if SeasonMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Season already exists', '', '')

        serializer = SeasonSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getSeasonSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
       
        size_data = SeasonMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Company Accounts ──────────────────────────────────────────────────────────

class GetCompanyAccountsList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = CompanyAccountsMas.objects.filter(tenant_id=tenant_id)
        serializer = CompanyAccountsSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class CompanyAccountsMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if CompanyAccountsMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'CompanyAccounts already exists', '', '')

        serializer = CompanyAccountsSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'CompanyAccounts Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class CompanyAccountsMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(CompanyAccountsMas, id=id, tenant_id=tenant_id)
        serializer = CompanyAccountsSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(CompanyAccountsMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if CompanyAccountsMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'CompanyAccounts already exists', '', '')

        serializer = CompanyAccountsSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getCompanyAccountsSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        size_data = CompanyAccountsMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Buyer Style No ────────────────────────────────────────────────────────────

class GetBuyerStyleNoList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = BuyerStyleNoMas.objects.filter(tenant_id=tenant_id)
        serializer = BuyerStyleNoSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class BuyerStyleNoMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # # data['tenant_id'] = tenant_id

        name = data.get('name')

        if BuyerStyleNoMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'BuyerStyleNo already exists', '', '')

        serializer = BuyerStyleNoSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'BuyerStyleNo Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class BuyerStyleNoMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(BuyerStyleNoMas, id=id, tenant_id=tenant_id)
        serializer = BuyerStyleNoSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(BuyerStyleNoMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if BuyerStyleNoMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'BuyerStyleNo already exists', '', '')

        serializer = BuyerStyleNoSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class getBuyerStyleNoSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')    

        size_data = BuyerStyleNoMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', size_data, '', 200)


## ─── Marketing Manager ─────────────────────────────────────────────────────────

class GetMarketingManagerList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = MarketingManagerMas.objects.filter(tenant_id=tenant_id)
        serializer = MarketingManagerSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class MarketingManagerMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # # data['tenant_id'] = tenant_id

        name = data.get('name')

        if MarketingManagerMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'MarketingManager already exists', '', '')

        serializer = MarketingManagerSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'MarketingManager Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class MarketingManagerMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(MarketingManagerMas, id=id, tenant_id=tenant_id)

        serializer = MarketingManagerSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(MarketingManagerMas, id=id, tenant_id=tenant_id)

        data = request.data.copy()
        if 'id' in data and data['id'] == '':
            data.pop('id')

        name = data.get('name')

        if MarketingManagerMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'MarketingManager already exists', '', '')

        serializer = MarketingManagerSerializer(obj, data=data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetMarketingManagerSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')        

        data = MarketingManagerMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', data, '', 200)


## ─── Merchandiser ──────────────────────────────────────────────────────────────

class GetMerchandiserList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token, error = AuthService.get_bearer_token(request)
        if error:
            return error

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = MerchantMas.objects.filter(tenant_id=tenant_id)
        serializer = MerchantMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class MerchantMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        # data['tenant_id'] = tenant_id

        name = data.get('name')

        if MerchantMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Merchandiser already exists', '', '')

        serializer = MerchantMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save(tenant_id=tenant_id,created_time=timezone.now(), updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Merchandiser Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class MerchantMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(MerchantMas, id=id, tenant_id=tenant_id)
        serializer = MerchantMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj = get_object_or_404(MerchantMas, id=id, tenant_id=tenant_id)

        data = request.data.copy()
        if 'id' in data and data['id'] == '':
            data.pop('id')

        name = data.get('name')

        if MerchantMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Merchandiser already exists', '', '')

        serializer = MerchantMasSerializer(obj, data=data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetMerchandiserSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')        

        data = MerchantMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')

        return api_response('false', '', 'success', '', data, '', 200)


## ─── User SB ───────────────────────────────────────────────────────────────────

class GetUserSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = User.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values("value", "name=F('username')")
        return api_response('false', '', 'success', '', data, '', 200)


## Buyer Department Master    
## Buyer Department Master    

class GetBuyerDeptList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data       = BuyerDeptMas.objects.filter(tenant_id=tenant_id)
        serializer = BuyerDeptSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class BuyerDeptMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data             = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        if BuyerDeptMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Buyer Department already exists', '', '')

        serializer = BuyerDeptSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Buyer Department Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class BuyerDeptMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(BuyerDeptMas, id=id, tenant_id=tenant_id)
        serializer = BuyerDeptSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(BuyerDeptMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if BuyerDeptMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Buyer Department already exists', '', '')

        serializer = BuyerDeptSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetBuyerDeptSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')     

        data = BuyerDeptMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)
    
## Buyer Department Master    
## Buyer Department Master    


class GetSizeGroupSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')       

        data = SizeGroupMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)


## Size Master
## Size Master

class GetSizeList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data       = SizeMas.objects.filter(tenant_id=tenant_id)
        serializer = SizeSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class SizeMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        if SizeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Size already exists', '', '')

        serializer = SizeSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Size Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class SizeMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(SizeMas, id=id, tenant_id=tenant_id)
        serializer = SizeSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(SizeMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if SizeMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Size already exists', '', '')

        serializer = SizeSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetSizeSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')       

        data = SizeMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)

## Size Master
## Size Master
## Size Master


## Responsibility Master
## Responsibility Master       


from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

class GetResponsibilityList(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        # ── base queryset ─────────────────────────────────────────────
        queryset = ResponsibilityMas.objects.filter(
            tenant_id=tenant_id
        ).order_by('id')

        # ── search filter ─────────────────────────────────────────────
        postdata = request.data

        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        # ── pagination ────────────────────────────────────────────────
        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = ResponsibilitySerializer(result_page, many=True)

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            serializer.data,
            '',
            200
        )


class ResponsibilityMasAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
        if ResponsibilityMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Responsibility already exists', '', '')

        serializer = ResponsibilitySerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Responsibility Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class ResponsibilityMasDetailAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(ResponsibilityMas, id=id, tenant_id=tenant_id)
        serializer = ResponsibilitySerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(ResponsibilityMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if ResponsibilityMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Responsibility already exists', '', '')

        serializer = ResponsibilitySerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetResponsibilitySB(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')        

        data = ResponsibilityMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)
    
    ## Responsibility Master
    ## Responsibility Master

   
   ## Activity Master
   ## Activity Master

class GetActivityList(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = ActivityMas.objects.select_related(
            'responsible_id'
        ).filter(
            tenant_id=tenant_id
        ).order_by('id')

        postdata = request.data

        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)

        result_page = paginator.paginate_queryset(queryset, request)
        serializer  = ActivitySerializer(result_page, many=True)

        return api_response('false', queryset.count(), '', '', serializer.data, '', 200)


class ActivityMasAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
        if ActivityMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Activity already exists', '', '')

        serializer = ActivitySerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Activity Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class ActivityMasDetailAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        obj        = get_object_or_404(ActivityMas, id=id, tenant_id=tenant_id)
        serializer = ActivitySerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        obj  = get_object_or_404(ActivityMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if ActivityMas.objects.filter(
            name__iexact=name,
            tenant_id=tenant_id
        ).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Activity already exists', '', '')

        serializer = ActivitySerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetActivitySB(APIView, UserMixin):
    permission_classes     = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error
        
        data = ActivityMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)    
class GetKeyActivitySB(APIView, UserMixin):
    permission_classes     = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error
        
        data = ActivityMas.objects.filter(status=1, tenant_id=tenant_id,key_activity=1).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)    
    
   ## Activity Master
   ## Activity Master

   ## Tailor Master
   ## Tailor Master
class GetTailorList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data       = TailorMas.objects.filter(tenant_id=tenant_id)
        serializer = TailorSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')


class TailorMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        if TailorMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Tailor already exists', '', '')

        serializer = TailorSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Tailor Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class TailorMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(TailorMas, id=id, tenant_id=tenant_id)
        serializer = TailorSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(TailorMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if TailorMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Tailor already exists', '', '')

        serializer = TailorSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetTailorSB(APIView, UserMixin):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')       

        data = TailorMas.objects.filter(status=1, tenant_id=tenant_id).annotate(value=F('id')).values('value', 'name')
        return api_response('false', '', 'success', '', data, '', 200)


   ## Tailor Master
   ## Tailor Master
   ## Tailor Master