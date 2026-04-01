

from core.services.api_response  import api_response
from rest_framework.views import APIView

import json
from apps.client_user.models.fabric.cbr_po_allocation_sizewise import CbrPoAllocationSizewise
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from rest_framework.pagination import PageNumberPagination



class getMarkerCreation(APIView):

    def post(self, request):

        post_data = request.data

        rawData = MesCuttingMarkerMas.objects.filter( style_id = post_data.get('style_id'), color_id = post_data.get('color_id'),fabric_id = post_data.get('fabric_id'))        
        
        if rawData :

            serializer = MesCuttingMarkerMasSerializer(rawData, many=True)
    
            return_data = serializer.data[0]

            return_data['header_sizes'] = CbrPoAllocationSizewise.objects.filter(po_id=1,color_id=1).values('size_id','size__name') 


            for marker in return_data['marker_list']:

                for size in marker['size_list'] :
                    size_id = size['size_id']  
                    marker['size_id' + str(size_id)] = size['qty']             
            
            pre_marker_size = len(return_data['marker_list'])             
            
            for i in range(10 - pre_marker_size):

                obj = {
                    "marker_name": 'M ' + str(i + 2),  
                    "ley_length": 1.5,
                    "cons" : 0,
                    "total" : 0
                }
                
                for size in return_data['header_sizes'] :
                    size_id = size['size_id']  
                    obj['size_id' + str(size_id)] = 0   

                return_data['marker_list'].append(obj)                    
        
        else :           

            return_data = {}
            
            return_data['header_sizes'] = CbrPoAllocationSizewise.objects.filter(po_id=1,color_id=1).values('size_id','size__name')  
            return_data['marker_list'] = []

            for i in range(10):
                obj = {
                    "marker_name": 'M ' + str(i + 1),  
                    "ley_length": 1.5,
                    "cons" : 0,
                    "total" : 0
                }

                for size in return_data['header_sizes'] :
                    size_id = size['size_id']  

                    obj['size_id' + str(size_id)] = 0           

                return_data['marker_list'].append(obj)
                    

        return api_response('false', '', 'success','', return_data ,'',200)
    
class UpdateMarkerMas(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)


            if ndata.get('id'): 
                
                
                marker_mas_id = ndata['id']
                instance = MesCuttingMarkerMas.objects.get(id=marker_mas_id)
                serializer = MesCuttingMarkerMasSerializer(instance, data=ndata)

            else :      
                
                print('add')

                serializer = MesCuttingMarkerMasSerializer(data=ndata)

            if serializer.is_valid():
                serializer.save()        
                return api_response('true', '', 'success','Marker updated', '' ,'',200)
            
            else :                
                return api_response('false','', 'error','', serializer.errors,'',500)  
        else :            
            return api_response('false','', 'error','','Invalid Data','',500)
        

class getCuttingMarkerList(APIView):

    def post(self, request):

        queryset = MesCuttingMarkerMas.objects.all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)


        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesCuttingMarkerMasSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
