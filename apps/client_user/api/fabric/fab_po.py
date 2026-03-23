from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny


from core.services.api_response  import api_response
from django.db import connection

from apps.client_user.models.fabric.fab_po_list import FabPoList
from apps.client_user.serializers.fabric.fab_po_list_serializer import FabricPoListSerializer
from apps.client_user.paginators.fabric.pagination import PoPagination
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q


class getFabPoListApi(APIView):
    
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        queryset = FabPoList.objects.all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(po_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)


        result_page = paginator.paginate_queryset(queryset, request)

        serializer = FabricPoListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)

      