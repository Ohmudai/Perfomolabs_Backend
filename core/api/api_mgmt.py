

from core.services.api_response  import api_response
from rest_framework.views import APIView

from core.models.api_management import  ApiConfigModel, ApiParamConfigModel
from core.models import Company

from core.serializers.api_mgmt import  ApiSerializer, ApiListSerializer,ConnectionAuthSerializer, ApiParamsSerializer

from rest_framework.pagination import PageNumberPagination
from django.db.models import Q


from core.models.api_management import ConnectionAuthModel, ApiConfigModel

from core.serializers.company_serializer import CompanySerializer

class getActiveCompanyList(APIView):

    def post(self, request):

        queryset = Company.objects.all()

        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = CompanySerializer(result_page,many=True)

        return api_response('false',total_count,'','',serializer.data,'',200)


class SaveConnectionAuth(APIView):

    def post(self, request):

        cmp_id = request.data.get('company_id')
        authdetails = request.data.get('authdetails', [])


        duplicates = []

        for row in authdetails:

            is_exists = ConnectionAuthModel.objects.filter(
                company_id=cmp_id,
                name=row.get('name'),
                auth_type=row.get('auth_type')
            ).exists()

            if is_exists:
                duplicates.append(row.get('name'))
                continue

            ConnectionAuthModel.objects.create(
                company_id=cmp_id,
                s_no=row.get('s_no'),
                name=row.get('name'),
                auth_type=row.get('auth_type')
            )

        return api_response(
            'true',
            0,
            'success',
            f'Saved Successfully. Duplicate Records: {", ".join(duplicates)}',
            [],
            200
        )
        
class getCompanyConnList(APIView):

    def post(self, request):

        company_id = request.data.get('company_id')

        queryset = ConnectionAuthModel.objects.filter(
            company_id=company_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ConnectionAuthSerializer(result_page, many=True)

        auth_type_map = {
            'no_auth': 'No Auth',
            'api_key': 'API Key',
            'bearer_token': 'Bearer Token',
            'jwt_bearer': 'JWT Bearer',
            'basic_auth': 'Basic Auth'
        }

        for dt in serializer.data:
            dt['auth_det'] = dt['auth_type']
            dt['auth_type'] = auth_type_map.get(dt['auth_type'],dt['auth_type'])

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
            
class DeleteConnection(APIView):

    def post(self, request, pk):

        deleted_count, _ = ConnectionAuthModel.objects.filter(id=pk).delete()

        if deleted_count:
            return api_response(
                toast='true',
                rowCount=1,
                msg_type='success',
                msg='Connection deleted successfully',
                data=[],
                errors='',
                http_status=200
            )

        return api_response(
            toast='true',
            rowCount=0,
            msg_type='error',
            msg='Record not found',
            data=[],
            errors='',
            http_status=404
        )

    
class SaveConnectionAuthDetails(APIView):

    def post(self, request):

        connection_id = request.data.get('connection_id')

        instance = ConnectionAuthModel.objects.filter(
            id=connection_id
        ).first()

        if not instance:
            return api_response(
                'true',
                0,
                'error',
                'Connection not found',
                [],
                404
            )

        serializer = ConnectionAuthSerializer(
            instance,
            data=request.data,
            partial=True
        )

        if not serializer.is_valid():
            return api_response(
                'true',
                0,
                'error',
                'Validation Error',
                serializer.errors,
                400
            )

        serializer.save()

        return api_response(
            'true',
            0,
            'success',
            'Updated Successfully',
            serializer.data,
            200
        )
    
class getAuthApiDet(APIView):

    def post(self, request):

        connection_id = request.data.get('connection_id')

        queryset = ConnectionAuthModel.objects.filter(
            id=connection_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ConnectionAuthSerializer(result_page, many=True)

        auth_type_map = {
            'no_auth': 'No Auth',
            'api_key': 'API Key',
            'bearer_token': 'Bearer Token',
            'jwt_bearer': 'JWT Bearer',
            'basic_auth': 'Basic Auth'
        }

        for dt in serializer.data:
            dt['auth_det'] = dt['auth_type']
            dt['auth_type'] = auth_type_map.get(dt['auth_type'],dt['auth_type'])

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getAuthDet(APIView):

    def get(self, request, pk):

        instance = ConnectionAuthModel.objects.get(pk=pk)

        serializer = ConnectionAuthSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    
## santhosh end
    

class getApiList(APIView):

    def post(self, request):

        company_id = request.data.get('company_id')
        connection_id = request.data.get('connection_id')

        queryset = ApiConfigModel.objects.filter(
            company_id=company_id, connection_id = connection_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ApiListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    

class SaveApi(APIView) :
    
    def post(self, request) :     

        data = request.data

        obj_id = data.get('id')
        company_id = data.get('company_id')
        connection_id = data.get('connection_id')
        api_name = data.get('api_name')

        if obj_id : 

            PreCheck = ApiConfigModel.objects.filter(company_id = company_id, connection_id = connection_id).exclude(id=obj_id)

            if PreCheck :
                
                return api_response('true',0,'warning','API Already Exist', '', 200)

            else  :

                preDt = ApiConfigModel.objects.get(id=obj_id)
                
                if preDt : 
                    serializer = ApiSerializer(preDt, data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Updated', serializer.data, 200)  
                    else :                
                        return api_response('true',0,'error','Error ', serializer.errors, 500)  

        else : 
            preDt = ApiConfigModel.objects.filter(company_id = company_id, connection_id = connection_id, api_name = api_name)

            if preDt : 
                return api_response('true',0,'warning','API Already Exist', '', 200)
            else : 
                serializer = ApiSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()                
                    return api_response('true',0,'success','Saved ', serializer.data, 200)  
                else :
                    return api_response('false','', 'error','Saved', '',serializer.errors, 500)  
            
class getApi(APIView):

    def get(self, request, pk):

        instance = ApiConfigModel.objects.get(pk=pk)

        serializer = ApiSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    
class getApiParams(APIView):

    def get(self, request, api_id):

        instances = ApiParamConfigModel.objects.filter(api_id=api_id)

        serializer = ApiParamsSerializer(instances, many=True)

        

        return api_response('false',0,'','', serializer.data, 200)  
    


