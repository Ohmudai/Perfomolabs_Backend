from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny


from core.services.api_response  import api_response
from django.db import connection

from apps.client_user.models.fabric.fab_po_list import FabPoList
from apps.client_user.serializers.fabric.fab_po_list_serializer import FabricPoListSerializer
from apps.client_user.paginators.fabric.pagination import PoPagination
from rest_framework.pagination import PageNumberPagination


class getFabPoListApi(APIView):
    
    permission_classes = [AllowAny]
    authentication_classes = []



    def post(self, request):

        queryset = FabPoList.objects.all().order_by('id')

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = FabricPoListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), 'success',connection.queries, serializer.data,'',200)

    


    def put(self, request, id):
        obj = MesFabricGodownMas.objects.get(id=id)

        serializer = FabricGodownMasSerializer(obj, data=request.data)

        if serializer.is_valid():
            serializer.save()
            # return Response(serializer.data)

        # return Response(serializer.errors)

    def delete(self, request, id):
        obj = MesFabricGodownMas.objects.get(id=id)
        obj.delete()

        # return Response({"message": "Deleted Successfully"})