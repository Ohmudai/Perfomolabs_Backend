

from core.services.api_response  import api_response
from rest_framework.views import APIView
from apps.client_user.services.marker_service import get_marker_data , get_qty_details, get_ply_details, get_header_sizes
from apps.client_user.services.layer_service import get_max_lay_no

from django.db.models import Q

from core.models.user.users import User
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel

from apps.client_user.serializers.planner.pl_config import UserListSerializer, UserConfigSerializer

from rest_framework.pagination import PageNumberPagination




class listUsers(APIView):

    def post(self, request):

        data = request.data

        queryset = User.objects.all().order_by('username')
        
        search =  data.get('search')

        if search:
            queryset = queryset.filter(Q(username__icontains=search)) 

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = UserListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getUserConfig(APIView):

    def get(self, request, user_id):

        queryset = PlUserConfigModel.objects.filter(user_id = user_id).first()

        if queryset and queryset.exists():
                    
            serializer = UserConfigSerializer(queryset)

            return api_response('false',0, '','', serializer.data,'',200)
        
        else :
            data = {}
            data['user_id'] = user_id
            return api_response('false',0, '','', data,'',200)