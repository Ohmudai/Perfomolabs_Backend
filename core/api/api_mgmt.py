

from core.services.api_response  import api_response
from rest_framework.views import APIView

from core.models.api_management import  ApiConfigModel

from core.serializers.api_mgmt import  ApiSerializer, ApiListSerializer

from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
    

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
    
