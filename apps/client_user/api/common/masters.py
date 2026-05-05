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
class TenantListCreateAPI(APIView):

    permission_classes = []
    authentication_classes = []
    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)

            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            admin_user = User.objects.filter(user_id=user_id).first()

            if not admin_user:
                return None, Response({"error": "Forbidden"}, status=403)

            return admin_user, None

        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

    def get(self, request):
        admin_user, error = self.get_admin_user(request)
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
            admin_user, error = self.get_admin_user(request)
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
class TenantDetailAPI(APIView):

    permission_classes = []
    authentication_classes = []
    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)

            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            admin_user = User.objects.filter(user_id=user_id).first()

            if not admin_user:
                return None, Response({"error": "Forbidden"}, status=403)

            return admin_user, None

        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)
        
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
        admin_user, error = self.get_admin_user(request)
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
        admin_user, error = self.get_admin_user(request)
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
        admin_user, error = self.get_admin_user(request)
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
class ColorListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all colors
        """
        try:
            colors = ColorMas.objects.all().order_by('-id')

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
class ColorDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return ColorMas.objects.get(pk=pk)
        except ColorMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve color
        """
        color = self.get_object(pk)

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

    def put(self, request, pk):
        """
        Update color
        """
        color = self.get_object(pk)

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
        color = self.get_object(pk)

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
class FabricTypeListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all fabric types
        """
        try:
            fabric_types = FabricTypeMas.objects.all().order_by('-id')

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
class FabricTypeDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return FabricTypeMas.objects.get(pk=pk)
        except FabricTypeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve fabric type
        """
        fabric_type = self.get_object(pk)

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
        fabric_type = self.get_object(pk)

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
        fabric_type = self.get_object(pk)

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
class FinishFabricListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all finish fabrics
        """
        try:
            finish_fabrics = FinishFabricMas.objects.all().order_by('-id')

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
class FinishFabricDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return FinishFabricMas.objects.get(pk=pk)
        except FinishFabricMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve finish fabric
        """
        finish_fabric = self.get_object(pk)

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
        finish_fabric = self.get_object(pk)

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
        finish_fabric = self.get_object(pk)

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
class GrayFabricTypeListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all gray fabric types
        """
        try:
            gray_fabric_types = GrayFabricTypeMas.objects.all().order_by('-id')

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
class GrayFabricTypeDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return GrayFabricTypeMas.objects.get(pk=pk)
        except GrayFabricTypeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve gray fabric type
        """
        gray_fabric_type = self.get_object(pk)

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
        gray_fabric_type = self.get_object(pk)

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
        gray_fabric_type = self.get_object(pk)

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
class BuyerListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all buyers
        """
        try:
            buyers = BuyerMas.objects.all().order_by('-id')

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
            data = parse_request_data(request)

            serializer = BuyerSerializer(data=data)

            if serializer.is_valid():

                buyer = serializer.save(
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
class BuyerDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return BuyerMas.objects.get(pk=pk)
        except BuyerMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve buyer
        """
        buyer = self.get_object(pk)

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
        buyer = self.get_object(pk)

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
        buyer = self.get_object(pk)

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
class SizeListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all sizes
        """
        try:
            sizes = SizeMas.objects.all().order_by('-id')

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
class SizeDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return SizeMas.objects.get(pk=pk)
        except SizeMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve size
        """
        size = self.get_object(pk)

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
        size = self.get_object(pk)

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
        size = self.get_object(pk)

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
class SizeGroupListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all size groups
        """
        try:
            size_groups = SizeGroupMas.objects.all().order_by('-id')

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
class SizeGroupDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return SizeGroupMas.objects.get(pk=pk)
        except SizeGroupMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve size group
        """
        size_group = self.get_object(pk)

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
        size_group = self.get_object(pk)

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
        size_group = self.get_object(pk)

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
class PartyListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all parties
        """
        try:
            parties = PartyMas.objects.all().order_by('-id')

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
class PartyDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return PartyMas.objects.get(pk=pk)
        except PartyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve party
        """
        party = self.get_object(pk)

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
        party = self.get_object(pk)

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
        party = self.get_object(pk)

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
class CurrencyListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all currencies
        """
        try:
            currencies = CurrencyMas.objects.all().order_by('-id')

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
class CurrencyDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return CurrencyMas.objects.get(pk=pk)
        except CurrencyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve currency
        """
        currency = self.get_object(pk)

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

    def put(self, request, pk):
        """
        Update currency
        """
        currency = self.get_object(pk)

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
        currency = self.get_object(pk)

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
class HsnListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all HSNs
        """
        try:
            hsns = HsnMas.objects.all().order_by('-id')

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
class HsnDetailAPI(APIView):

    permission_classes = [AllowAny]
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
        hsn = self.get_object(pk)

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
        hsn = self.get_object(pk)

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
        hsn = self.get_object(pk)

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
class UomListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all UOMs
        """
        try:
            uoms = UomMas.objects.all().order_by('-id')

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
class UomDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return UomMas.objects.get(pk=pk)
        except UomMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve UOM
        """
        uom = self.get_object(pk)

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
        uom = self.get_object(pk)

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
        uom = self.get_object(pk)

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

class getPartySB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from party_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)

class getCompanySB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from company_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)

class getBuyerSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from buyer_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)

class getUomSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from uom_mas where is_active = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        
        return api_response('false','', 'success','',size_data,'',200)
    
class geColorSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from color_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        
        return api_response('false','', 'success','',size_data,'',200)
    
class getFabtypeSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from mes_fabric_type where active = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        return api_response('false','', 'success','',size_data,'',200)
    
class getFabSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from mes_fabric_mas where active = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        
        return api_response('false','', 'success','',size_data,'',200)
    

class getMillSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from mes_mill_mas where active = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        return api_response('false','', 'success','',size_data,'',200)
class getProcesssSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, name from mes_process_mas where active = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        return api_response('false','', 'success','',size_data,'',200)

# COMMON MASTERS SELECTBOX DATA
# COMMON MASTERS SELECTBOX DATA