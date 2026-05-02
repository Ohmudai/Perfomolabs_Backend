from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django.utils import timezone
from apps.client_user.paginators.common.pagination import MasterPagination
import json
from core.services.api_response  import api_response
from core.services.auth_service import AuthService
from django.shortcuts import get_object_or_404
import json
from apps.client_user.services.raw_query_service import RawQueryService

from apps.client_user.models.Common.gray_fabric_type import GrayFabricTypeMas
from apps.client_user.serializers.common.gray_fabric_type_serializer import GrayFabricTypeSerializer

from apps.client_user.models.Common.finish_fabric import FinishFabricMas
from apps.client_user.serializers.common.finish_fabric_serializer import FinishFabricSerializer

from apps.client_user.models.Common.fabric_type import FabricTypeMas
from apps.client_user.serializers.common.fabric_type_serializer import FabricTypeSerializer

from apps.client_user.models.Common import CurrencyMas
from apps.client_user.serializers.common.currency_serializer import CurrencySerializer


## Gray Fabric Master
## Gray Fabric Master

class GetGrayFabricTypeList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = GrayFabricTypeMas.objects.all()
        serializer = GrayFabricTypeSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class GrayFabricTypeMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if GrayFabricTypeMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'GrayFabricType already exists',
                '',
                ''
            )

        serializer = GrayFabricTypeSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'GrayFabricType Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class GrayFabricTypeMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(GrayFabricTypeMas, id=id)

        serializer = GrayFabricTypeSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(GrayFabricTypeMas, id=id)

        name = request.data.get('name')

      
        if GrayFabricTypeMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'GrayFabricType already exists',
                '',
                ''
            )

        serializer = GrayFabricTypeSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )
    
class getGrayFabricTypeSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from gray_fabric_type_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    
    

## Gray Fabric Master
## Gray Fabric Master


## Finish Fabric
## Finish Fabric



class GetFinishFabricList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = FinishFabricMas.objects.all()
        serializer = FinishFabricSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class FinishFabricMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

      
        if FinishFabricMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'FinishFabric already exists',
                '',
                ''
            )

        serializer = FinishFabricSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'FinishFabric Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class FinishFabricMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(FinishFabricMas, id=id)

        serializer = FinishFabricSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(FinishFabricMas, id=id)

        name = request.data.get('name')

      
        if FinishFabricMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'FinishFabric already exists',
                '',
                ''
            )

        serializer = FinishFabricSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )
    
class getFinishFabricSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from finish_fabric_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Finish Fabric
## Finish Fabric
## Finish Fabric


## Fabric Type Master
## Fabric Type Master

class GetFabricTypeList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = FabricTypeMas.objects.all()
        serializer = FabricTypeSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class FabricTypeMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if FabricTypeMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'FabricType already exists',
                '',
                ''
            )

        serializer = FabricTypeSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'FabricType Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class FabricTypeMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(FabricTypeMas, id=id)

        serializer = FabricTypeSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(FabricTypeMas, id=id)

        name = request.data.get('name')

      
        if FabricTypeMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'FabricType already exists',
                '',
                ''
            )

        serializer = FabricTypeSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )
    
class getFabricTypeSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from fabric_type_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Fabric Type
## Fabric Type
## Fabric Type


## Currency Master
## Currency Master

class GetCurrencyList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = CurrencyMas.objects.all()
        serializer = CurrencySerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class CurrencyMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if CurrencyMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Currency already exists',
                '',
                ''
            )

        serializer = CurrencySerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Currency Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class CurrencyMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(CurrencyMas, id=id)

        serializer = CurrencySerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(CurrencyMas, id=id)

        name = request.data.get('name')

      
        if CurrencyMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Currency already exists',
                '',
                ''
            )

        serializer = CurrencySerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )
    
class getCurrencySB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from currency_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Currency
## Currency
## Currency