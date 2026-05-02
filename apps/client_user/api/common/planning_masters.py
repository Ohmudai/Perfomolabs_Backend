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
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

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
            serializer.save(updated_time=timezone.now())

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
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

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
            serializer.save(updated_time=timezone.now())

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
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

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
            serializer.save(updated_time=timezone.now())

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
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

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
            serializer.save(updated_time=timezone.now())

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


## Order Style No Master
## Order Style No Master

class GetOrderStyleNoList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = OrderStyleNoMas.objects.all()
        serializer = OrderStyleNoSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class OrderStyleNoMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if OrderStyleNoMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'OrderStyleNo already exists',
                '',
                ''
            )

        serializer = OrderStyleNoSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'OrderStyleNo Added',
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
 
class OrderStyleNoMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(OrderStyleNoMas, id=id)

        serializer = OrderStyleNoSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(OrderStyleNoMas, id=id)

        name = request.data.get('name')

      
        if OrderStyleNoMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'OrderStyleNo already exists',
                '',
                ''
            )

        serializer = OrderStyleNoSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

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
    
class getOrderStyleNoSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from order_style_no where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Order Style No
## Order Style No
## Order Style No


## Style Type Master
## Style Type Master

class GetStyleTypeList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = StyleTypeMas.objects.all()
        serializer = StyleTypeSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class StyleTypeMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if StyleTypeMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'StyleType already exists',
                '',
                ''
            )

        serializer = StyleTypeSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'StyleType Added',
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
 
class StyleTypeMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(StyleTypeMas, id=id)

        serializer = StyleTypeSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(StyleTypeMas, id=id)

        name = request.data.get('name')

      
        if StyleTypeMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'StyleType already exists',
                '',
                ''
            )

        serializer = StyleTypeSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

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
    
class getStyleTypeSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from style_type where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Style Type
## Style Type
## Style Type


## Season Master
## Season Master

class GetSeasonList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = SeasonMas.objects.all()
        serializer = SeasonSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class SeasonMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if SeasonMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Season already exists',
                '',
                ''
            )

        serializer = SeasonSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'Season Added',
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
 
class SeasonMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(SeasonMas, id=id)

        serializer = SeasonSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(SeasonMas, id=id)

        name = request.data.get('name')

      
        if SeasonMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Season already exists',
                '',
                ''
            )

        serializer = SeasonSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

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
    
class getSeasonSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from season where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Season
## Season
## Season


## Company Accounts Master
## Company Accounts Master

class GetCompanyAccountsList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = CompanyAccountsMas.objects.all()
        serializer = CompanyAccountsSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class CompanyAccountsMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if CompanyAccountsMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'CompanyAccounts already exists',
                '',
                ''
            )

        serializer = CompanyAccountsSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'CompanyAccounts Added',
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
 
class CompanyAccountsMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(CompanyAccountsMas, id=id)

        serializer = CompanyAccountsSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(CompanyAccountsMas, id=id)

        name = request.data.get('name')

      
        if CompanyAccountsMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'CompanyAccounts already exists',
                '',
                ''
            )

        serializer = CompanyAccountsSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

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
    
class getCompanyAccountsSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from company_accounts where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Company Accounts
## Company Accounts
## Company Accounts


## Buyer Style No Master
## Buyer Style No Master

class GetBuyerStyleNoList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = BuyerStyleNoMas.objects.all()
        serializer = BuyerStyleNoSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class BuyerStyleNoMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
      
        if BuyerStyleNoMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'BuyerStyleNo already exists',
                '',
                ''
            )

        serializer = BuyerStyleNoSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'BuyerStyleNo Added',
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
 
class BuyerStyleNoMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(BuyerStyleNoMas, id=id)

        serializer = BuyerStyleNoSerializer(obj)

        return api_response('true',0,'success','Data fetched',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(BuyerStyleNoMas, id=id)

        name = request.data.get('name')

      
        if BuyerStyleNoMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'BuyerStyleNo already exists',
                '',
                ''
            )

        serializer = BuyerStyleNoSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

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
    
class getBuyerStyleNoSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from buyer_style_no where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)    

## Buyer Style No
## Buyer Style No
## Buyer Style No



## Marketing Manager Master
## Marketing Manager Master

class GetMarketingManagerList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MarketingManagerMas.objects.all()
        serializer = MarketingManagerSerializer(data, many=True)

        return api_response('true', 0, 'success', '', serializer.data, '')


class MarketingManagerMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        if 'users_id' in data:
           data['users'] = data.pop('users_id')

        name = data.get('name')

        if MarketingManagerMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'MarketingManager already exists',
                '',
                ''
            )

        serializer = MarketingManagerSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'MarketingManager Added',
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


class MarketingManagerMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MarketingManagerMas, id=id)

        serializer = MarketingManagerSerializer(obj)

        return api_response('true', 0, 'success', 'Data fetched', serializer.data, '')

    def post(self, request, id):

        obj = get_object_or_404(MarketingManagerMas, id=id)

        data = request.data.copy()  

        # Remove empty id if sent from frontend
        if 'id' in data and data['id'] == '':
            data.pop('id')

        # Rename users_id to users for ForeignKey
        if 'users_id' in data:
            data['users'] = data.pop('users_id')

        name = data.get('name')

        if MarketingManagerMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'MarketingManager already exists', '', '')

        serializer = MarketingManagerSerializer(obj, data=data, partial=True)  

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

class GetMarketingManagerSB(APIView):

    def post(self, request):

        Query = "select id as value,name from marketing_manager_mas where status = %s;"

        data = RawQueryService.fetch_all(Query, [1])

        return api_response('false', '', 'success', '', data, '', 200)


## Marketing Manager Master
## Marketing Manager Master


## Merchandiser Master
## Merchandiser Master

class GetMerchandiserList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MerchantMas.objects.all()
        serializer = MerchantMasSerializer(data, many=True)

        return api_response('true', 0, 'success', '', serializer.data, '')


class MerchantMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        if 'users_id' in data:
           data['users'] = data.pop('users_id')

        name = data.get('name')

        if MerchantMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Merchandiser already exists',
                '',
                ''
            )

        serializer = MerchantMasSerializer(data=data)

        if serializer.is_valid():
            serializer.save(created_time=timezone.now(), updated_time=timezone.now())

            return api_response(
                'true',
                0,
                'success',
                'Merchandiser Added',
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


class MerchantMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MerchantMas, id=id)

        serializer = MerchantMasSerializer(obj)

        return api_response('true', 0, 'success', 'Data fetched', serializer.data, '')

    def post(self, request, id):

        obj = get_object_or_404(MerchantMas, id=id)

        data = request.data.copy()

        # Remove empty id if sent from frontend
        if 'id' in data and data['id'] == '':
            data.pop('id')

        # Rename users_id to users for ForeignKey
        if 'users_id' in data:
            data['users'] = data.pop('users_id')

        name = data.get('name')

        if MerchantMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Merchandiser already exists', '', '')

        serializer = MerchantMasSerializer(obj, data=data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())

            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetMerchandiserSB(APIView):

    def post(self, request):

        Query = "select id as value,name from merchandiser_mas where status = %s;"

        data = RawQueryService.fetch_all(Query, [1])

        return api_response('false', '', 'success', '', data, '', 200)


## Merchandiser Master
## Merchandiser Master


##User SB
##User SB

class GetUserSB(APIView):

    def post(self, request):

        Query = "select user_id as value,username as name from users;"

        data = RawQueryService.fetch_all(Query, [])

        return api_response('false', '', 'success', '', data, '', 200)

##User SB
##User SB