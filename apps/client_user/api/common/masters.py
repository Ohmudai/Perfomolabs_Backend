from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django.utils import timezone
from apps.client_user.paginators.common.pagination import MasterPagination
import json
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.serializers.common.company_serializer import CompanySerializer
from apps.client_user.serializers.common.tenant_serializer import TenantSerializer
from core.models import Tenant, Company, User, Department
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.serializers.common.color_serializer import ColorSerializer

from apps.client_user.models.Common.fabric_type import FabricTypeMas
from apps.client_user.serializers.common.fabric_type_serializer import FabricTypeSerializer

from apps.client_user.models.Common.finish_fabric import FinishFabricMas
from apps.client_user.serializers.common.finish_fabric_serializer import FinishFabricSerializer

from apps.client_user.models.Common.gray_fabric_type import GrayFabricTypeMas
from apps.client_user.serializers.common.gray_fabric_type_serializer import GrayFabricTypeSerializer

from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.serializers.common.buyer_serializer import BuyerSerializer

from apps.client_user.models.Common.size import SizeMas
from apps.client_user.serializers.common.size_serializer import SizeSerializer

from apps.client_user.models.Common import SizeGroupMas
from apps.client_user.serializers.common.sizegroup_serializer import SizeGroupSerializer

from apps.client_user.models.Common import PartyMas
from apps.client_user.serializers.common.party_serializer import PartySerializer

from apps.client_user.models.Common import CurrencyMas
from apps.client_user.serializers.common.currency_serializer import CurrencySerializer

from apps.client_user.models.Common import UomMas
from apps.client_user.serializers.common.uom_serializer import UomSerializer


from apps.client_user.models.Common import HsnMas
from apps.client_user.serializers.common.hsn_serializer import HsnSerializer

from core.services.api_response  import api_response
from apps.client_user.services.raw_query_service import RawQueryService

from core.mixins.user_mixin import UserMixin

def parse_request_data(request):
    """
    Parse request data whether it's JSON or FormData
    """
    if request.content_type and 'application/json' in request.content_type:
        try:
            return json.loads(request.body)
        except:
            return {}
    else:
        data = {}
        for key in request.POST:
            data[key] = request.POST[key]
        return data


@method_decorator(csrf_exempt, name='dispatch')
class CompanyListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all companies
        """
        try:
            companies = CompanyMas.objects.all().order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(companies, request)

            serializer = CompanySerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Companies fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new company
        """
        try:
            data = parse_request_data(request)

            serializer = CompanySerializer(data=data)

            if serializer.is_valid():
                company = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': CompanySerializer(company).data,
                    'status': True,
                    'message': 'Company created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:
                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class CompanyDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return CompanyMas.objects.get(pk=pk)
        except CompanyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = CompanySerializer(company)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Company retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = CompanySerializer(company, data=data, partial=True)

            if serializer.is_valid():

                company = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': CompanySerializer(company).data,
                    'status': True,
                    'message': 'Company updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        company.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Company deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class TenantListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error

        try:
            tenants = Tenant.objects.filter(
                company_id=admin_user.company_id,
                deleted_at__isnull=True
            ).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(tenants, request)

            serializer = TenantSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data,
                message='Tenants fetched successfully'
            )

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new company
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            # company_id = admin_user.company_id
            data = parse_request_data(request)

            serializer = TenantSerializer(data=data)

            if serializer.is_valid():
                tenant = serializer.save(
                    company=admin_user.company,   # use object, not id (better)
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                return JsonResponse({
                    'result': TenantSerializer(tenant).data,
                    'status': True,
                    'message': 'Tenant created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:
                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class TenantDetailAPI(APIView,UserMixin):

    permission_classes = []
    authentication_classes = []
        
    def get_object(self, pk, admin_user):
        try:
            return Tenant.objects.get(
                pk=pk,
                company_id=admin_user.company_id,
                deleted_at__isnull=True
            )
        except Tenant.DoesNotExist:
            return None

    def get(self, request, pk):
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        tenant = self.get_object(pk, admin_user)
        if not tenant:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Tenant not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = TenantSerializer(tenant)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Tenant retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        tenant = self.get_object(pk, admin_user)

        if not tenant:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Tenant not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = TenantSerializer(tenant, data=data, partial=True)

            if serializer.is_valid():

                tenant = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': TenantSerializer(tenant).data,
                    'status': True,
                    'message': 'Tenant updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        tenant = self.get_object(pk, admin_user)

        if not tenant:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Tenant not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)
        tenant.deleted_at = timezone.now()
        tenant.save()
        # tenant.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Tenant deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)



@method_decorator(csrf_exempt, name='dispatch')
class ColorListCreateAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all colors
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            colors = ColorMas.objects.filter(company_id=admin_user.company_id ).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(colors, request)

            serializer = ColorSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Colors fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new color
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = ColorSerializer(data=data)

            if serializer.is_valid():

                color = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': ColorSerializer(color).data,
                    'status': True,
                    'message': 'Color created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class ColorDetailAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return ColorMas.objects.get(pk=pk, company_id= admin_user.company_id)
        except ColorMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve color
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        color = self.get_object(pk, admin_user)

        if not color:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Color not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = ColorSerializer(color)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Color retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def post(self, request, pk):
        """
        Update color
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        color = self.get_object(pk, admin_user)

        if not color:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Color not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = ColorSerializer(color, data=data, partial=True)

            if serializer.is_valid():

                color = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': ColorSerializer(color).data,
                    'status': True,
                    'message': 'Color updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete color
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        color = self.get_object(pk, admin_user)

        if not color:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Color not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        color.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Color deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class FabricTypeListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all fabric types
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            fabric_types = FabricTypeMas.objects.filter(company_id=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(fabric_types, request)

            serializer = FabricTypeSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Fabric Types fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new fabric type
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = FabricTypeSerializer(data=data)

            if serializer.is_valid():

                fabric_type = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': FabricTypeSerializer(fabric_type).data,
                    'status': True,
                    'message': 'Fabric Type created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class FabricTypeDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return FabricTypeMas.objects.get(pk=pk, company_id= admin_user.company_id)
        except FabricTypeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        fabric_type = self.get_object(pk, admin_user)

        if not fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = FabricTypeSerializer(fabric_type)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Fabric Type retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        fabric_type = self.get_object(pk, admin_user)

        if not fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = FabricTypeSerializer(fabric_type, data=data, partial=True)

            if serializer.is_valid():

                fabric_type = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': FabricTypeSerializer(fabric_type).data,
                    'status': True,
                    'message': 'Fabric Type updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        fabric_type = self.get_object(pk, admin_user)

        if not fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        fabric_type.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Fabric Type deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class FinishFabricListCreateAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all finish fabrics
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            finish_fabrics = FinishFabricMas.objects.filter(company_id=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(finish_fabrics, request)

            serializer = FinishFabricSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Finish Fabrics fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new finish fabric
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = FinishFabricSerializer(data=data)

            if serializer.is_valid():

                finish_fabric = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': FinishFabricSerializer(finish_fabric).data,
                    'status': True,
                    'message': 'Finish Fabric created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class FinishFabricDetailAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return FinishFabricMas.objects.get(pk=pk, company_id=admin_user.company_id)
        except FinishFabricMas.DoesNotExist:
            return None

    def get(self, request, pk):
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        finish_fabric = self.get_object(pk,admin_user)

        if not finish_fabric:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Finish Fabric not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = FinishFabricSerializer(finish_fabric)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Finish Fabric retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update finish fabric
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        finish_fabric = self.get_object(pk, admin_user)

        if not finish_fabric:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Finish Fabric not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = FinishFabricSerializer(finish_fabric, data=data, partial=True)

            if serializer.is_valid():

                finish_fabric = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': FinishFabricSerializer(finish_fabric).data,
                    'status': True,
                    'message': 'Finish Fabric updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete finish fabric
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        finish_fabric = self.get_object(pk, admin_user)

        if not finish_fabric:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Finish Fabric not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        finish_fabric.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Finish Fabric deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class GrayFabricTypeListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all gray fabric types
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            gray_fabric_types = GrayFabricTypeMas.objects.filter(company=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(gray_fabric_types, request)

            serializer = GrayFabricTypeSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Gray Fabric Types fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new gray fabric type
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = GrayFabricTypeSerializer(data=data)

            if serializer.is_valid():

                gray_fabric_type = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': GrayFabricTypeSerializer(gray_fabric_type).data,
                    'status': True,
                    'message': 'Gray Fabric Type created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class GrayFabricTypeDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return GrayFabricTypeMas.objects.get(pk=pk, company_id=admin_user.company_id)
        except GrayFabricTypeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve gray fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        gray_fabric_type = self.get_object(pk, admin_user)

        if not gray_fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Gray Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = GrayFabricTypeSerializer(gray_fabric_type)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Gray Fabric Type retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update gray fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        gray_fabric_type = self.get_object(pk, admin_user)

        if not gray_fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Gray Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = GrayFabricTypeSerializer(gray_fabric_type, data=data, partial=True)

            if serializer.is_valid():

                gray_fabric_type = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': GrayFabricTypeSerializer(gray_fabric_type).data,
                    'status': True,
                    'message': 'Gray Fabric Type updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete gray fabric type
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        gray_fabric_type = self.get_object(pk, admin_user)

        if not gray_fabric_type:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Gray Fabric Type not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        gray_fabric_type.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Gray Fabric Type deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class BuyerListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all buyers
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            buyers = BuyerMas.objects.filter(tenant_id=admin_user.tenant_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(buyers, request)

            serializer = BuyerSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Buyers fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new buyer
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = BuyerSerializer(data=data)

            if serializer.is_valid():

                buyer = serializer.save(
                    tenant_id=admin_user.tenant_id,
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': BuyerSerializer(buyer).data,
                    'status': True,
                    'message': 'Buyer created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class BuyerDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return BuyerMas.objects.get(pk=pk, company_id=admin_user.company_id)
        except BuyerMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve buyer
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        buyer = self.get_object(pk, admin_user)

        if not buyer:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Buyer not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = BuyerSerializer(buyer)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Buyer retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update buyer
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        buyer = self.get_object(pk, admin_user)

        if not buyer:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Buyer not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = BuyerSerializer(buyer, data=data, partial=True)

            if serializer.is_valid():

                buyer = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': BuyerSerializer(buyer).data,
                    'status': True,
                    'message': 'Buyer updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors),
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete buyer
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        buyer = self.get_object(pk, admin_user)

        if not buyer:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Buyer not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        buyer.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Buyer deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class SizeListCreateAPI(APIView,UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all sizes
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            sizes = SizeMas.objects.filter(company_id = admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(sizes, request)

            serializer = SizeSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Sizes fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new size
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = SizeSerializer(data=data)

            if serializer.is_valid():

                size = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': SizeSerializer(size).data,
                    'status': True,
                    'message': 'Size created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class SizeDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return SizeMas.objects.get(pk=pk, company_id= admin_user.company_id)
        except SizeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve size
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size = self.get_object(pk,admin_user)

        if not size:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = SizeSerializer(size)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Size retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update size
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size = self.get_object(pk, admin_user)

        if not size:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = SizeSerializer(size, data=data, partial=True)

            if serializer.is_valid():

                size = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': SizeSerializer(size).data,
                    'status': True,
                    'message': 'Size updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete size
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size = self.get_object(pk, admin_user)

        if not size:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        size.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Size deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class SizeGroupListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all size groups
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            size_groups = SizeGroupMas.objects.filter(company_id=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(size_groups, request)

            serializer = SizeGroupSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Size Groups fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new size group
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = SizeGroupSerializer(data=data)

            if serializer.is_valid():

                size_group = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': SizeGroupSerializer(size_group).data,
                    'status': True,
                    'message': 'Size Group created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class SizeGroupDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return SizeGroupMas.objects.get(pk=pk, company_id= admin_user.company_id)
        except SizeGroupMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve size group
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size_group = self.get_object(pk, admin_user)

        if not size_group:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size Group not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = SizeGroupSerializer(size_group)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Size Group retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update size group
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size_group = self.get_object(pk, admin_user)

        if not size_group:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size Group not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = SizeGroupSerializer(size_group, data=data, partial=True)

            if serializer.is_valid():

                size_group = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': SizeGroupSerializer(size_group).data,
                    'status': True,
                    'message': 'Size Group updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete size group
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        size_group = self.get_object(pk, admin_user)

        if not size_group:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Size Group not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        size_group.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Size Group deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class PartyListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all parties
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            parties = PartyMas.objects.filter(company_id=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(parties, request)

            serializer = PartySerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Parties fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new party
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = PartySerializer(data=data)

            if serializer.is_valid():

                party = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': PartySerializer(party).data,
                    'status': True,
                    'message': 'Party created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class PartyDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return PartyMas.objects.get(pk=pk, company_id=admin_user.company_id)
        except PartyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve party
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        party = self.get_object(pk, admin_user)

        if not party:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Party not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = PartySerializer(party)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Party retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update party
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        party = self.get_object(pk, admin_user)

        if not party:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Party not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = PartySerializer(party, data=data, partial=True)

            if serializer.is_valid():

                party = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': PartySerializer(party).data,
                    'status': True,
                    'message': 'Party updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete party
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        
        party = self.get_object(pk,admin_user)

        if not party:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Party not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        party.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Party deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class CurrencyListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all currencies
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            currencies = CurrencyMas.objects.filter(company_id= admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(currencies, request)

            serializer = CurrencySerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='Currencies fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new currency
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = CurrencySerializer(data=data)

            if serializer.is_valid():

                currency = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': CurrencySerializer(currency).data,
                    'status': True,
                    'message': 'Currency created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class CurrencyDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return CurrencyMas.objects.get(pk=pk)
        except CurrencyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve currency
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        currency = self.get_object(pk,admin_user)

        if not currency:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Currency not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = CurrencySerializer(currency)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Currency retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def post(self, request, pk):
        """
        Update currency
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        currency = self.get_object(pk, admin_user)

        if not currency:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Currency not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = CurrencySerializer(currency, data=data, partial=True)

            if serializer.is_valid():

                currency = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': CurrencySerializer(currency).data,
                    'status': True,
                    'message': 'Currency updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete currency
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        currency = self.get_object(pk, admin_user)

        if not currency:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Currency not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        currency.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Currency deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class HsnListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all HSNs
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            hsns = HsnMas.objects.filter(company_id= admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(hsns, request)

            serializer = HsnSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='HSNs fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new HSN
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = HsnSerializer(data=data)

            if serializer.is_valid():

                hsn = serializer.save(
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': HsnSerializer(hsn).data,
                    'status': True,
                    'message': 'HSN created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class HsnDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk):
        try:
            return HsnMas.objects.get(pk=pk)
        except HsnMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve HSN
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        hsn = self.get_object(pk,admin_user)

        if not hsn:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'HSN not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = HsnSerializer(hsn)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'HSN retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update HSN
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        hsn = self.get_object(pk,admin_user)

        if not hsn:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'HSN not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = HsnSerializer(hsn, data=data, partial=True)

            if serializer.is_valid():

                hsn = serializer.save()

                return JsonResponse({
                    'result': HsnSerializer(hsn).data,
                    'status': True,
                    'message': 'HSN updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete HSN
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        hsn = self.get_object(pk, admin_user)

        if not hsn:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'HSN not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        hsn.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'HSN deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


@method_decorator(csrf_exempt, name='dispatch')
class UomListCreateAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        """
        List all UOMs
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            uoms = UomMas.objects.filter(company_id=admin_user.company_id).order_by('-id')

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(uoms, request)

            serializer = UomSerializer(result_page, many=True)

            return paginator.get_paginated_response(serializer.data, message='UOMs fetched successfully')

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """
        Create new UOM
        """
        try:
            admin_user, error = self.get_user_or_error(request)
            if error:
                return error
            data = parse_request_data(request)

            serializer = UomSerializer(data=data)

            if serializer.is_valid():

                uom = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )

                return JsonResponse({
                    'result': UomSerializer(uom).data,
                    'status': True,
                    'message': 'UOM created successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=201)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class UomDetailAPI(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def get_object(self, pk, admin_user):
        try:
            return UomMas.objects.get(pk=pk, company_id = admin_user.company_id)
        except UomMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve UOM
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        uom = self.get_object(pk, admin_user)

        if not uom:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'UOM not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        serializer = UomSerializer(uom)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'UOM retrieved successfully',
            'toast': 'false',
            'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """
        Update UOM
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        uom = self.get_object(pk, admin_user)

        if not uom:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'UOM not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = UomSerializer(uom, data=data, partial=True)

            if serializer.is_valid():

                uom = serializer.save(updated_time=timezone.now())

                return JsonResponse({
                    'result': UomSerializer(uom).data,
                    'status': True,
                    'message': 'UOM updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:

                error_messages = []

                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """
        Delete UOM
        """
        admin_user, error = self.get_user_or_error(request)
        if error:
            return error
        uom = self.get_object(pk, admin_user)

        if not uom:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'UOM not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        uom.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'UOM deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


    
# COMMON MASTERS SELECTBOX DATA
# COMMON MASTERS SELECTBOX DATA

class getPartySB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM party_mas
            WHERE status = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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


class getCompanySB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM company_mas
            WHERE status = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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


class getMonthSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                concat(year(MIN(date)),'-',DATE_FORMAT(MIN(date),'%%m'),'-','01') as value,
                concat(SUBSTRING(monthname(MIN(date)),1,3),' - ', year(MIN(date))) as name
            FROM (
                SELECT * FROM (
                    SELECT adddate('2025-01-01', t4.i*10000 + t3.i*1000 + t2.i*100 + t1.i*10 + t0.i) date
                    FROM 
                        (select 0 i union select 1 union select 2 union select 3 union select 4 union select 5 union select 6 union select 7 union select 8 union select 9) t0,
                        (select 0 i union select 1 union select 2 union select 3 union select 4 union select 5 union select 6 union select 7 union select 8 union select 9) t1,
                        (select 0 i union select 1 union select 2 union select 3 union select 4 union select 5 union select 6 union select 7 union select 8 union select 9) t2,
                        (select 0 i union select 1 union select 2 union select 3 union select 4 union select 5 union select 6 union select 7 union select 8 union select 9) t3,
                        (select 0 i union select 1 union select 2 union select 3 union select 4 union select 5 union select 6 union select 7 union select 8 union select 9) t4
                ) v
                WHERE date BETWEEN '2026-01-01' AND '2027-12-01'
            ) x
            GROUP BY year(date), month(date)
            ORDER BY year(date), month(date)
        """

        size_data = RawQueryService.fetch_all(
            Query,
            []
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


class getBuyerSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM buyer_mas
            WHERE status = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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


class getUomSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM uom_mas
            WHERE is_active = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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
    

class geColorSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM color_mas
            WHERE status = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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
    

class getFabtypeSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM mes_fabric_type
            WHERE active = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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
    

class getFabSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM mes_fabric_mas
            WHERE active = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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
    

class getMillSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM mes_mill_mas
            WHERE active = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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


class getProcesssSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM mes_process_mas
            WHERE active = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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


class getEmblishSB(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        Query = """
            SELECT 
                id AS value,
                name
            FROM embellishment_mas
            WHERE status = %s
            AND tenant_id = %s
        """

        size_data = RawQueryService.fetch_all(
            Query,
            [1, tenant_id]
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

# COMMON MASTERS SELECTBOX DATA
# COMMON MASTERS SELECTBOX DATA