

from core.services.api_response  import api_response
from rest_framework.views import APIView

from core.mixins.user_mixin import UserMixin

from django.db.models import Q

from core.models.user.users import User
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.models.planner.pl_product_config import PlProductConfigModel
from apps.client_user.models.planner.pl_company_config import PlCmpConfigModel
from apps.client_user.models.Common.company import CompanyMas

from apps.client_user.serializers.planner.pl_config import UserListSerializer, UserConfigSerializer
from apps.client_user.serializers.planner.pl_cmp_config import PlCompanyConfigSerializer
from apps.client_user.serializers.planner.pl_product_config import ProductConfigSerializer
from apps.client_user.serializers.common.company_serializer import CompanySerializer

from rest_framework.pagination import PageNumberPagination




class listUsers(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data

        queryset = User.objects.filter(tenant_id=tenant_id).all().order_by('username')
        
        search =  data.get('search')

        if search:
            queryset = queryset.filter(Q(username__icontains=search)) 

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = UserListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getUserConfig(APIView,UserMixin):

    def get(self, request, user_id):
        
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        queryset = PlUserConfigModel.objects.filter(user_id = user_id, tenant_id = tenant_id).first()

        if queryset:
                    
            serializer = UserConfigSerializer(queryset)

            data = serializer.data
            data['res_ids'] = data['res_ids'].split(',')
            data['instant_team_ids'] = data['instant_team_ids'].split(',')

            return api_response('false',0, '','', data,'',200)
        
        else :
            data = {}
            data['user'] = user_id
            return api_response('false',0, '','', data,'',200)
        
class SaveUserConfig(APIView, UserMixin):

    def post(self, request):

        data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error


        data['instant_team_ids'] = ','.join(map(str, data.get('instant_team_ids', [])))
        data['res_ids'] = ','.join(map(str, data.get('res_ids', [])))

        data['tenant'] = tenant_id
        
        instance = PlUserConfigModel.objects.filter(user = data.get('user'), tenant=tenant_id).first()

        if instance:
                    
            serializer = UserConfigSerializer(instance,data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)
        
        else :            
            
            serializer = UserConfigSerializer(data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)


class listCompany(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data

        queryset = CompanyMas.objects.filter(tenant_id=tenant_id).all().order_by('name')
        
        search =  data.get('search')

        if search:
            queryset = queryset.filter(Q(name__icontains=search)) 

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = CompanySerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    

class getCmpConfig(APIView,UserMixin):

    def get(self, request, cmp_id):
        
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        queryset = PlCmpConfigModel.objects.filter(cmp = cmp_id, tenant_id = tenant_id).first()

        if queryset:
                    
            serializer = PlCompanyConfigSerializer(queryset)

            data = serializer.data

            return api_response('false',0, '','', data,'',200)
        
        else :
            data = {}
            data['cmp'] = cmp_id
            return api_response('false',0, '','', data,'',200)
        
class SaveCmpConfig(APIView, UserMixin):

    def post(self, request):

        data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error


        data['tenant'] = tenant_id
        
        instance = PlCmpConfigModel.objects.filter(cmp = data.get('cmp'), tenant=tenant_id).first()

        print(instance)

        if instance:
                    
            serializer = PlCompanyConfigSerializer(instance,data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)
        
        else :            
            
            serializer = PlCompanyConfigSerializer(data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)


class SaveProductConfig(APIView, UserMixin):

    def post(self, request):

        data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error


        data['ie_user_ids'] = ','.join(map(str, data.get('ie_user_ids', [])))
        data['planner_user_ids'] = ','.join(map(str, data.get('planner_user_ids', [])))
        data['fabric_dept_activity'] = ','.join(map(str, data.get('fabric_dept_activity', [])))
        data['mm_dept_activity'] = ','.join(map(str, data.get('mm_dept_activity', [])))
        data['pattern_dept_activity'] = ','.join(map(str, data.get('pattern_dept_activity', [])))
        data['sampling_dept_activity'] = ','.join(map(str, data.get('sampling_dept_activity', [])))

        data['tenant'] = tenant_id
        
        instance = PlProductConfigModel.objects.filter(tenant=tenant_id).first()

        if instance:
                    
            serializer = ProductConfigSerializer(instance,data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)
        
        else :            
            
            serializer = ProductConfigSerializer(data=data)

            if serializer.is_valid() :
                serializer.save()
                return api_response('true',0, 'success','Config Updated', '','',200)
            else :                
                return api_response('false',0, '','', serializer.errors,'',200)


class getProductConfig(APIView,UserMixin):

    def get(self, request):
        
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        queryset = PlProductConfigModel.objects.filter(tenant_id = tenant_id).first()

        if queryset:
                    
            serializer = ProductConfigSerializer(queryset)

            data = serializer.data
            data['ie_user_ids'] = data['ie_user_ids'].split(',')
            data['planner_user_ids'] = data['planner_user_ids'].split(',')
            data['fabric_dept_activity'] = data['fabric_dept_activity'].split(',')
            data['mm_dept_activity'] = data['mm_dept_activity'].split(',')
            data['pattern_dept_activity'] = data['pattern_dept_activity'].split(',')
            data['sampling_dept_activity'] = data['sampling_dept_activity'].split(',')

            return api_response('false',0, '','', data,'',200)
        
        else :
            data = {}
            return api_response('false',0, '','', data,'',200)