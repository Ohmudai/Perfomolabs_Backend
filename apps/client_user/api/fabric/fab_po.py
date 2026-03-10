from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny


from core.services.api_response  import api_response

from apps.client_user.models.fabric.fab_po_list import FabPoList
from apps.client_user.serializers.fabric.fab_po_list_serializer import FabricPoListSerializer
from apps.client_user.paginators.fabric.pagination import PoPagination


class getFabPoListApi(APIView):
    
    permission_classes = [AllowAny]
    authentication_classes = []

    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


    def post(self, request):
        
        serializer_class = FabricPoListSerializer
        queryset = FabPoList.objects.all().order_by('id')
        pagination_class = PoPagination 
        return api_response('false', 'success','', queryset,'',200)
    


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