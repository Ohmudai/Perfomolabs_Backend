

from core.services.api_response  import api_response
from rest_framework.views import APIView

from core.mixins.user_mixin import UserMixin

from django.db.models import Q

from core.models.user.users import User
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel

from apps.client_user.serializers.planner.pl_config import UserListSerializer, UserConfigSerializer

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

        print(instance)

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
