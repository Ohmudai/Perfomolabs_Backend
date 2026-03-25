

from core.services.api_response  import api_response
from rest_framework.views import APIView

from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.models.fabric.fab_po_list import FabPoList
from apps.client_user.serializers.fabric.mes_fab_grn_mas_serializer import MesFabricGrnMasSerializer
from apps.client_user.serializers.fabric.fab_po_list_serializer import FabricPoListSerializer
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer


from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from core.models.auth.session_authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
import json



class getGrnDetails(APIView) :
  
    @authentication_classes([SessionAuthentication])
    @permission_classes([IsAuthenticated])

    def get(self, request, fab_po_id):
        
        # gets po information from po table

        po_data = FabPoList.objects.only('po_no','po_date','po_party','style_no','fab_name','fab_type','fab_color','fab_mill','fab_width','po_qty').get(pk=fab_po_id)   

        s_po_data = FabricPoListSerializer(po_data)
        
        data = MesFabricGrnMas.objects.filter(fab_po_id=fab_po_id).first()    

        if data:

            s_grn_data = MesFabricGrnMasSerializer(data)

            return_data = s_grn_data.data

            po_data = s_po_data.data

            return_data['po_no'] = po_data['po_no']
            return_data['po_date'] = po_data['po_date']
            return_data['po_party'] = po_data['po_party']
            return_data['style_no'] = po_data['style_no']
            return_data['fab_name'] = po_data['fab_name']
            return_data['fab_type'] = po_data['fab_type']
            return_data['fab_color'] = po_data['fab_color']
            return_data['fab_mill'] = po_data['fab_mill']
            return_data['fab_width'] = po_data['fab_width']
            return_data['po_qty'] = po_data['po_qty']

            return_data['le'] = len(return_data['roll_list'])

            roll_count = len(return_data['roll_list'])

            if roll_count < 20:

                for i in range(20 - roll_count):
                    return_data['roll_list'].append({
                        "roll_no": 'Roll no : ' + str( roll_count + i + 1),
                    })

            
            return api_response('false','', 'success','', return_data,'',200)
        
        else:

            obj = s_po_data.data
            obj['fab_po_id'] = fab_po_id

            obj['roll_list'] = [ { 'roll_no' : 'Roll no : ' + str(index+1), 'roll_wt' : 0.000 } for index in range(20)]
           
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

            if ndata.get('id'):

                print('edit')

                grn_id = ndata['id']
                instance = MesFabricGrnMas.objects.get(id=grn_id)
                serializer = MesFabricGrnMasSerializer(instance, data=ndata)

            else :      
                
                print('add')

                serializer = MesFabricGrnMasSerializer(data=ndata)

            if serializer.is_valid():

                serializer.save()
        
                return api_response('false','', 'success','',{ 'grn_id' : serializer.data['id'], 'fab_po_id' : serializer.data['fab_po_id'] },'',200)
            
            else :                
                return api_response('false','', 'success','', serializer.errors,'',200)  
        else :            
            return api_response('false','', 'success','','Invalid Data','',200)

class getFabGrnListApi(APIView):

    authentication_classes = []

    def post(self, request, fab_po_id):

        queryset = MesFabricGrnMas.objects.all().order_by('id').filter(fab_po_id = fab_po_id)

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesFabricGrnMasSerializer(result_page, many=True)

        return api_response('false',queryset.count(), 'success','', serializer.data,'',200)
    

class getGrnRolls(APIView) :

    def get(self, request, grn_id) :
        
        RawData = MesFabricGrnDet.objects.only('id').filter(grn_id=grn_id)
        
        serializer = MesFabricGrnDetSerializer(RawData, many=True)
        
        return api_response('false','', 'success','', serializer.data,'',200)