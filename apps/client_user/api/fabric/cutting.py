

from core.services.api_response  import api_response
from rest_framework.views import APIView
from apps.client_user.services.marker_service import get_marker_data , get_qty_details


from django.db import connection
import json
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails

from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from apps.client_user.serializers.fabric.cbr_po_clrwise import CbrPoClrListSerializer
from apps.client_user.serializers.fabric.cbr_po_details_serializer import CbrPoListSerializer
from rest_framework.pagination import PageNumberPagination

from django_mysql.models import GroupConcat
from django.db.models import Sum



class getCutPlanList(APIView):

    def post(self, request):

        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(po_id__icontains=search))

            # ,'po__buyer_ord_dt','po__buyer_ex_fac_dt','po__buyer_name,po__style_no

        queryset = CbrPoClrwise.objects.values('po_id','po__buyer_ord_no','po__buyer_ord_dt','po__buyer_ex_fac_dt','po__buyer_name','po__style_no','po__style_type','po__style_id').annotate(color_ids=GroupConcat('color_id'),color_names=GroupConcat('color__name'),ord_qty=Sum('qty'),cut_ord_qty=Sum('cut_ord_qty'))        
       
        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = CbrPoClrListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)




class getMarkerCreation(APIView):

    def post(self, request):

        post_data = request.data

        rawData = MesCuttingMarkerMas.objects.filter( style_id = post_data.get('style_id'), color_id = post_data.get('color_id'),fabric_id = post_data.get('fabric_id'))        
        
        if rawData :

            serializer = MesCuttingMarkerMasSerializer(rawData, many=True)
    
            return_data = serializer.data[0]

            return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id=152,color_id=35).values('size_id','size__name') 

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
            
            return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id=152,color_id=35).values('size_id','size__name')  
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

            if ndata.get('id') :                
                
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


  
class getLayPlan(APIView) :
    
    def post(self, request) :     

        data = request.data

        return_data = {}            
        return_data['total_plies'] = 0            

        return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id=152,color_id=35).values('size_id','size__name')

        MarkerQ =  """select * from (select id as marker_mas_id from mes_cutting_marker_mas where style_id = %s and color_id = %s and fabric_id = %s)x left join (select id as marker_id, marker_mas_id, marker_name, total, cons, ley_length from mes_cutting_marker_det)y on x.marker_mas_id = y.marker_mas_id"""


        with connection.cursor() as cursor:
            cursor.execute(MarkerQ, [1, 1, 1])

            columns = [col[0] for col in cursor.description]
            return_data['marker_list'] = [dict(zip(columns, row)) for row in cursor.fetchall()]

            for marker in return_data['marker_list']:

                marker['total_plies'] = 0
                marker['cut_plan_qty'] = 0

                MinQtyMarker =  """select z.id, z.marker_qty , min(z.marker_qty) as marker_qty, sz.qty,  round(sz.qty / min(z.marker_qty),0) as no_of_plies from (select id, marker_id, size_id, qty as marker_qty from mes_cutting_marker_sizes where qty > 0 and marker_id = %s)z left join (select size_id, qty from cbr_po_sizewise where po_id = %s and color_id = %s)sz on z.size_id = sz.size_id;"""

                with connection.cursor() as cursor:
                    cursor.execute(MinQtyMarker, [marker['marker_id'],152,35])
                
                    columns = [col[0] for col in cursor.description]
                    min_marker = [dict(zip(columns, row)) for row in cursor.fetchall()]

                    marker['no_of_plies'] = min_marker[0]['no_of_plies']

                
                sizeQ =  """select * from (select id, marker_id, size_id, qty as marker_qty from mes_cutting_marker_sizes where marker_id = %s)z left join (select size_id, qty from cbr_po_sizewise where po_id = %s and color_id = %s)sz on z.size_id = sz.size_id;"""

                with connection.cursor() as cursor:
                    cursor.execute(sizeQ, [marker['marker_id'],152,35])
                
                    columns = [col[0] for col in cursor.description]
                    marker['size'] = [dict(zip(columns, row)) for row in cursor.fetchall()]

                    for size in marker['size'] :

                       size['cut_plan_qty'] = size['marker_qty'] * marker['no_of_plies']
                       marker['cut_plan_qty'] += size['cut_plan_qty']
                       marker['size_id' + str(size['size_id'])] =  size['cut_plan_qty']          


                marker['lays'] = int(marker['no_of_plies']) / int(data['max_plies'])
                marker['total_fab_required'] = marker['cons'] * marker['total_plies']

                return_data['total_plies'] += marker['no_of_plies']

            for mk in return_data['marker_list']:
                mk['pli_perc'] = round(int(mk['total_plies']) / int(return_data['total_plies']) * 100,2)
                    
        return api_response('false','', 'success','', return_data,'',200)


class getOrderDetailsAndFirstMarker(APIView):

    def post(self, request):

        post_data = request.data

        return_data = {}

        # queryset = queryset = CbrPoDetails.objects.filter(style_id = post_data.get('style_id')).values('id','buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type').annotate(total_ord_qty=Sum('total_ord_qty')

        base_qs = CbrPoDetails.objects.filter(style_id=101)

        first_row = base_qs.values('buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type').first()

        total = base_qs.aggregate(total_qty=Sum('total_ord_qty'))
        po_ids = base_qs.aggregate(po_ids=GroupConcat('id'))

        result = {**first_row, **total, **po_ids}

        return_data['order_det'] =  result

        po_ids_list = result['po_ids'].split(',')

        ClrQ = CbrPoClrwise.objects.filter(po_id__in = po_ids_list).values('color_id','color__name').distinct()

        return_data['color_list'] = ClrQ

        for color in return_data['color_list'] : 
            
            marker_data = get_marker_data(po_ids_list,101,color['color_id'],1) 

            color['marker_list'] = marker_data['marker_list']
            color['header_sizes'] = marker_data['header_sizes']
            color['id'] = marker_data['id']

            color['qty_details'] = get_qty_details(po_ids_list,color['color_id'])

        return api_response('false', '', 'success','', return_data ,'',200)