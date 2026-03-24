

from core.services.api_response  import api_response
from rest_framework.views import APIView

from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.fab_po_list import FabPoList
from apps.client_user.serializers.fabric.mes_fab_grn_mas_serializer import MesFabricGrnMasSerializer
from apps.client_user.serializers.fabric.fab_po_list_serializer import FabricPoListSerializer


from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from core.models.auth.session_authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
import json



class getGrnDetails(APIView) :
  
    @authentication_classes([SessionAuthentication])
    @permission_classes([IsAuthenticated])

    def get(self, request, fab_po_id):
        
        data = MesFabricGrnMas.objects.filter(fab_po_id=fab_po_id).first()

        if data:

            serializer = MesFabricGrnMasSerializer(data)
            
            return api_response('false','', 'success','', serializer.data,'',200)
        else:
            RawData = FabPoList.objects.only('po_no','po_date','po_party','style_no','fab_name','fab_type','fab_color','fab_mill','fab_width','po_qty').get(pk=fab_po_id)

            serializer = FabricPoListSerializer(RawData)

            obj = serializer.data

            obj['empty_items'] = [ { 'roll_no' : index+1, 'roll_wt' : 0.000 } for index in range(20)]
           
            return api_response('false','', 'success','', obj,'',200)
        

class FabPoDetails(APIView) :
    def get(self, request, fab_po_id) :
         
        RawData = FabPoList.objects.only('po_no','po_date','po_party','style_no','fab_name','fab_type','fab_color','fab_mill','fab_width','po_qty').get(pk=fab_po_id)
         
        serializer = FabricPoListSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)

        

class updateGrnDetails(APIView) :
    
    def post(self, request) :      

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

        else :

            ndata = data

        serializer = MesFabricGrnMasSerializer(data=ndata)

        if serializer.is_valid():
            serializer.save()
            return api_response('false','', 'success','', serializer.errors,'',200)

        return api_response('false','', 'success','', serializer.errors,'',200)
    
    

        
class getFabGrnListApi(APIView):

    authentication_classes = []

    def post(self, request, fab_po_id):

        queryset = MesFabricGrnMas.objects.all().order_by('id').filter(fab_po_id = fab_po_id)

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesFabricGrnMasSerializer(result_page, many=True)

        return api_response('false',queryset.count(), 'success','', serializer.data,'',200)