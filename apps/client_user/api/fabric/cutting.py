

from core.services.api_response  import api_response
from rest_framework.views import APIView
from apps.client_user.services.marker_service import get_marker_data , get_qty_details, get_ply_details, get_header_sizes
from apps.client_user.services.layer_service import get_max_lay_no

from django.db.models import Q

from django.db import connection


import json
from django.db.models import F, Value, CharField
from django.db.models.functions import Concat, Cast

from apps.client_user.services.raw_query_service import RawQueryService
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel
from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas
from apps.client_user.models.fabric.mes_cutting_lay_entry_mas import MesCuttingLayEntryMasModel

from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from apps.client_user.serializers.fabric.mes_cutting_ply_mas_serializer import MesCuttingPlyMasSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_mas_serializer import MesCuttinglotPlanMasSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_get_serializer import MesCuttingLotPlanMasGetSerializer
from apps.client_user.serializers.fabric.mes_cutting_lay_entry_get_serializer import MesCuttingLayEntryGetSerializer
from apps.client_user.serializers.fabric.cbr_po_clrwise import CbrPoClrListSerializer
from apps.client_user.serializers.fabric.priorit_plan_list import CbrPriorityPlanListSerializer
from apps.client_user.serializers.fabric.mes_priority_plan_mas_serializer import MesPriorityPlanMaserializer
from apps.client_user.serializers.fabric.mes_cutting_fabric_req_mas_serializer import MesCuttingFabReqSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan import MesCuttingLotPlannSerializer
from apps.client_user.serializers.fabric.cbr_po_clrwise_list import CbrPoClrListnewSerializer
from apps.client_user.serializers.fabric.mes_bundle_number_list_serializer import MesCuttingBundleNumberListSerializer
from apps.client_user.serializers.fabric.mes_cut_bundle_stk_save_serilazer import CutBundleStkSaveSerializer
from apps.client_user.serializers.fabric.mes_cut_bundle_stk_serilazer import CutBundleStkSerializer

from apps.client_user.serializers.fabric.mes_cutting_rec_sm_serializer import MesCuttingRecSmGetSerializer

from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel
from core.mixins.user_mixin import UserMixin



from rest_framework.pagination import PageNumberPagination

from django_mysql.models import GroupConcat
from django.db.models import Sum



class getCutPlanList(APIView):

    def post(self, request):

        search =  request.POST.get('search')

        # if search:
        #     queryset = queryset.filter(Q(po_id__icontains=search))

        # queryset = CbrPoClrwise.objects.values('po__buyer_ord_no','po__buyer_ord_dt','po__buyer_ex_fac_dt','po__buyer_name','po__style_no','po__style_type','po__style_id').annotate(color_ids=GroupConcat('color_id',distinct=True),color_names=GroupConcat('color__name',distinct=True),ord_qty=Sum('qty'),cut_ord_qty=Sum('cut_ord_qty'))  

        if search:
            
            query = "select final.*, mes_fabric_mas.name as fab_name, mes_part_mas.name as part_name from (select po.*, fab_id, part_id, booking_cons, approved_cons, cut_width, fab_color_id from (select sum(qty) as ord_qty, sum(cut_ord_qty) as cut_ord_qty, style_type, cbr_po_details.style_id, cbr_po_details.buyer_ord_no,buyer_ord_dt,buyer_ex_fac_dt,buyer_name,cbr_po_details.style_no,group_concat(distinct cbr_po_clrwise.color_id) as color_ids, group_concat(distinct color_mas.name) as color_names from cbr_po_clrwise left join cbr_po_details on cbr_po_details.id = cbr_po_clrwise.po_id left join color_mas on color_mas.id = cbr_po_clrwise.color_id)po left join (select style_id, part_id, fab_id, booking_cons, approved_cons, cut_width, fab_color_id from cbr_fab_req_details)fab on po.style_id = fab.style_id WHERE po.buyer_ord_no LIKE CONCAT('%%', %s, '%%') group by fab_id, part_id)final left join mes_fabric_mas on mes_fabric_mas.id = final.fab_id left join mes_part_mas on mes_part_mas.id = final.part_id;"

            params = [search]

        else :
            
            query = "select final.*, mes_fabric_mas.name as fab_name, mes_part_mas.name as part_name from (select po.*, fab_id, part_id, booking_cons, approved_cons, cut_width, fab_color_id from (select sum(qty) as ord_qty, sum(cut_ord_qty) as cut_ord_qty, style_type, cbr_po_details.style_id, cbr_po_details.buyer_ord_no,buyer_ord_dt,buyer_ex_fac_dt,buyer_name,cbr_po_details.style_no,group_concat(distinct cbr_po_clrwise.color_id) as color_ids, group_concat(distinct color_mas.name) as color_names from cbr_po_clrwise left join cbr_po_details on cbr_po_details.id = cbr_po_clrwise.po_id left join color_mas on color_mas.id = cbr_po_clrwise.color_id)po left join (select style_id, part_id, fab_id, booking_cons, approved_cons, cut_width, fab_color_id from cbr_fab_req_details)fab on po.style_id = fab.style_id group by fab_id, part_id)final left join mes_fabric_mas on mes_fabric_mas.id = final.fab_id left join mes_part_mas on mes_part_mas.id = final.part_id;"
            
            params = []
      

        with connection.cursor() as cursor:
            cursor.execute(query, params)
            columns = [col[0] for col in cursor.description]
            data = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)
        
        result_page = paginator.paginate_queryset(data, request)

        serializer = CbrPoClrListSerializer(result_page, many=True)

        return api_response('false',len(data), '','', serializer.data,'',200)



class getOrderList(APIView,UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(po_id__icontains=search))

        queryset = CbrPoClrwise.objects.values('po__buyer_ord_no','po__buyer_ord_dt','po__buyer_ex_fac_dt','po__buyer_name','po__style_no','po__style_type','po__style_id','po__cbr').filter(tenant_id=tenant_id).annotate(color_ids=GroupConcat('color_id',distinct=True),color_names=GroupConcat('color__name',distinct=True),ord_qty=Sum('qty'),cut_ord_qty=Sum('cut_ord_qty'))  
       
        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)
        
        result_page = paginator.paginate_queryset(queryset, request)

        serializer = CbrPoClrListnewSerializer(result_page, many=True)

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
                    "ley_length": 0,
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
                    "ley_length": 0,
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


  
class getOrderDetailsAndFirstMarker(APIView):

    def post(self, request):

        post_data = request.data

        return_data = {}

        style_id = post_data.get('style_id')
        fabric_id = post_data.get('fabric_id')

        base_qs = CbrPoDetails.objects.filter(style_id=style_id)

        first_row = base_qs.values('buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type').first()

        total = base_qs.aggregate(total_qty=Sum('total_ord_qty'))
        po_ids = base_qs.aggregate(po_ids=GroupConcat('id'))

        result = {**first_row, **total, **po_ids}

        return_data['order_det'] =  result

        po_ids_list = result['po_ids'].split(',')


        ClrQ = CbrPoClrwise.objects.filter(po_id__in = po_ids_list).values(  gmt_color_id=F('color_id'),
    color__name=F('color__name')).distinct()

        return_data['color_list'] = ClrQ

        for color in return_data['color_list'] : 
            
            color['qty_details'] = get_qty_details(po_ids_list,color['gmt_color_id'])            
            marker_data = get_marker_data(po_ids_list,style_id,color['gmt_color_id'],fabric_id) 

            color['marker_list'] = marker_data['marker_list']
            color['header_sizes'] = marker_data['header_sizes']
            color['id'] = marker_data['id']       

        return api_response('false', '', 'success','', return_data ,'',200)
    

class getPrirityPlan(APIView):

    def post(self, request):

        post_data = request.data

        return_data = {}

        style_id = post_data.get('style_id')
        fabric_id = post_data.get('style_id')

        base_qs = CbrPoDetails.objects.filter(style_id=style_id)

        first_row = base_qs.values('buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type').first()

        total = base_qs.aggregate(total_qty=Sum('total_ord_qty'))
        po_ids = base_qs.aggregate(po_ids=GroupConcat('id'))

        result = {**first_row, **total, **po_ids}

        return_data['order_det'] =  result

        PlanQ = MesPriorityPlanMasModel.objects.filter(style_id = style_id).values('id', 'style_id', 'plan_no', 'po_ids', 'total_po_qty', 'process_ids')

        if PlanQ.exists():
             return_data['plan_list'] = list(PlanQ)
        else:
             return_data['plan_list'] = []

        for plan in return_data['plan_list'] :
            
            plan['po_ids'] = plan['po_ids'].split(',') 
            return_data['process_ids'] = plan['process_ids'].split(',') 


        return api_response('false', '', 'success','', return_data ,'',200)
    

class getPoNosForStyle(APIView):

    def post(self,request, style_id):

        queryset = CbrPoDetails.objects.filter(style_id=style_id).annotate(value=F('id'),name=Concat(F('po_no'),Value(' - '),Cast('po_ex_fac_dt', CharField()))).values('value', 'name', 'total_ord_qty')


        return api_response('false', '', 'success','', queryset ,'',200)
    
class getPriorotyNoList(APIView):

    def post(self, request):

        # queryset = MesPriorityPlanMasModel.objects.select_related('' \
        # '').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            
            query = "select * from (select *, (select name  from mes_fabric_mas where id = mk.fabric_id) as fabric_name, (select style_no from mes_style_mas where id = mk.style_id) as style_name, (select name  from mes_part_mas where id = mk.part_id) as part_name from (select id as plan_id, style_id, plan_no, po_ids, total_po_qty from mes_priority_plan_mas)plan left join (select id as marker_mas_id , fabric_id, fab_color_id, gmt_color_id, style_id, part_id from mes_cutting_marker_mas  group by part_id, fabric_id)mk on mk.style_id = plan.style_id)final WHERE style_name LIKE CONCAT('%%', %s, '%%');"
            
            params = [search]    

        else : 
            query = "select *, (select name  from mes_fabric_mas where id = mk.fabric_id) as fabric_name, (select style_no from mes_style_mas where id = mk.style_id) as style_name, (select name  from mes_part_mas where id = mk.part_id) as part_name from (select id as plan_id, style_id, plan_no, po_ids, total_po_qty from mes_priority_plan_mas)plan left join (select id as marker_mas_id , fabric_id, fab_color_id, gmt_color_id, style_id, part_id from mes_cutting_marker_mas group by part_id, fabric_id)mk on mk.style_id = plan.style_id;"
            
            params = []    

        with connection.cursor() as cursor:
            cursor.execute(query, params)
            columns = [col[0] for col in cursor.description]
            data = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)


        result_page = paginator.paginate_queryset(data, request)

        serializer = CbrPriorityPlanListSerializer(result_page, many=True)

        return api_response('false',len(data), '','', serializer.data,'',200)
    

class getOrderDetailsAndFirstPly(APIView):

    def post(self, request):

        post_data = request.data

        plan_id = post_data.get('plan_id')
        fabric_id = post_data.get('fabric_id')
        gmt_color_id = post_data.get('gmt_color_id')
        part_id = post_data.get('part_id')

        return_data = {}

        plan_data = MesPriorityPlanMasModel.objects.filter(id=plan_id).values('po_ids','style_id','total_po_qty').first()

        po_ids = plan_data['po_ids']
        style_id = plan_data['style_id']

        base_qs = CbrPoDetails.objects.filter(style_id=style_id)

        first_row = base_qs.values('buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type').first()

        result = {**first_row}

        return_data['order_det'] =  result

        po_ids_list = po_ids.split(',')

        return_data['color_list'] = CbrPoClrwise.objects.filter(po_id__in = po_ids_list).values('color_id','color__name').distinct()

        for color in return_data['color_list'] : 
            
            marker_data = get_ply_details(style_id,plan_id,fabric_id,part_id,color['color_id'], po_ids_list) 

            color['marker_list'] = marker_data['marker_list']
            color['header_sizes'] = marker_data['header_sizes']
            color['id'] = marker_data['id']
            color['style_id'] = style_id

            color['qty_details'] = get_qty_details(po_ids_list,color['color_id'])

        return api_response('false', '', 'success','', return_data ,'',200)
    

class UpdatePliesForMarker(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            if ndata.get('id') :                
                
                marker_mas_id = ndata['id']
                instance = MesCuttingPlyMasModel.objects.get(id=marker_mas_id)
                serializer = MesCuttingPlyMasSerializer(instance, data=ndata)

                if serializer.is_valid():
                    serializer.save()        
                    return api_response('true', '', 'success','Plies updated', '' ,'',200)
                            
                else :                
                    return api_response('false','', 'error','', serializer.errors,'',500)  
            else :              
                   
                serializer = MesCuttingPlyMasSerializer(data=ndata)

                if serializer.is_valid():

                    serializer.save()    

                    return api_response('true', '', 'success','Plies updated', '' ,'',200)
                else :
                                        
                    return api_response('true', '', 'success',serializer.errors, '' ,'',500)
        else :            
            return api_response('false','', 'error','',ndata,'',500)
        

class UpdatePriorityPlan(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)
            
            style_id = int(ndata['style_id'])
            process_ids = ndata['process_ids']

            response_data = []

            for dt in ndata['plan_list']:
                dt['style_id'] = style_id   
                dt['process_ids'] = process_ids   
 
                if dt.get('id'):
                    obj = MesPriorityPlanMasModel.objects.filter(id=dt['id']).first()
                    serializer = MesPriorityPlanMaserializer(obj, data=dt, partial=True)
                else:
                    serializer = MesPriorityPlanMaserializer(data=dt)

                if serializer.is_valid():
                    obj = serializer.save()
                    response_data.append(obj.id)
                else:
                    return api_response('false', '', '', '', serializer.errors, '', 400)

            return api_response('true', '', 'success','Plan Updated', '' ,'',200)
            

class getFabRequestList(APIView):

    def post(self, request):

        queryset = MesCuttingFabricReqMasModel.objects.select_related('style_id','plan_id','part', 'gmt_color_id', 'fabric_id', 'fabric_color_id').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        print(queryset.first().style_id)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesCuttingFabReqSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getFabRequest(APIView):

    def get(self, request, req_id):

        data = MesCuttingFabricReqMasModel.objects.filter(id=req_id).first()

        serializer = MesCuttingFabReqSerializer(data)

        return_data = serializer.data
        return_data['style_no'] = '001'
        return_data['garment_color'] = 'Red'
        return_data['fabric_color'] = 'Red'
        return_data['fabric_name'] = 'Single Jersy'
        return_data['uom'] = 'Mtrs'
        return_data['plan_no'] = 'Priority 1'
        return_data['request_from'] = 'Cutting'
        return_data['request_to'] = 'Fabric'

        return api_response('false','', '','', return_data,'',200)
class UpdateFabricRequest(APIView):

    def post(self, request):

        post_data = request.data

        obj = MesCuttingFabricReqMasModel.objects.get(pk=post_data.get('id'))

        serializer = MesCuttingFabReqSerializer(obj, data=post_data, partial=True)

        if serializer.is_valid():
            serializer.save()
                        
            return api_response('true','', 'success','','Request updated','',200)
        else:            
            return api_response('false','', 'warning','',serializer.errors,'',500)

class getStlyeSB(APIView) :
     
    def post(self,request) :

        Query = "select id as value, style_no as name from mes_style_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])

        
        return api_response('false','', 'success','',size_data,'',200)

    
class getPlanSB(APIView) :
     
    def post(self,request, style_id) :

        Query = "select id as value , plan_no as name, po_ids from mes_priority_plan_mas where style_id =  %s;"

        size_data = RawQueryService.fetch_all(Query, [style_id])
        
        
        return api_response('false','', 'success','',size_data,'',200)
class getFabricReqSB(APIView) :
     
    def post(self,request, style_id) :

        Query = "select id as value , id as name from mes_cutting_fabric_req_mas where style_id =  %s;"

        size_data = RawQueryService.fetch_all(Query, [style_id])
        
        
        return api_response('false','', 'success','',size_data,'',200)
class GmtColorSB(APIView) :
     
    def post(self,request, plan_id) :

        Query = "select gmt_color_id as value, (select name from color_mas where id = mes_cutting_fabric_req_mas.gmt_color_id) as name,  fabric_id, fabric_color_id from mes_cutting_fabric_req_mas where plan_id = %s;"

        size_data = RawQueryService.fetch_all(Query, [plan_id])
        
        return api_response('false','', 'success','',size_data,'',200)
class fabricSB(APIView) :
     
    def post(self,request, plan_id, gmt_color_id) :

        Query = "select fabric_id as value, (select name from mes_fabric_mas where id = fabric_id) as name, (select name from mes_fabric_type where id = fabric_id) as fabric_name , fabric_color_id,  (select name from color_mas where id = mes_cutting_fabric_req_mas.fabric_color_id) as fabric_color from mes_cutting_fabric_req_mas where plan_id = %s and gmt_color_id = %s;"

        size_data = RawQueryService.fetch_all(Query, [plan_id, gmt_color_id])
        
        return api_response('false','', 'success','',size_data,'',200)
class PartSBForLineISsue(APIView) :
     
    def post(self,request, style_id, gmt_color_id) :

        Query = "select id as value,name from mes_part_mas where id in (select part_id from mes_cut_bundle_stk where style_id = %s and gmt_color_id = %s);"

        size_data = RawQueryService.fetch_all(Query, [style_id, gmt_color_id])
        
        return api_response('false','', 'success','',size_data,'',200)
    
class PartSb(APIView) :
     
    def post(self,request, plan_id, gmt_color_id,fabric_id) :

        Query = "select part_id as value, (select name from mes_part_mas where id = part_id) as name from mes_cutting_fabric_req_mas where plan_id = %s and gmt_color_id = %s and part_id = %s;"

        size_data = RawQueryService.fetch_all(Query, [plan_id, gmt_color_id, fabric_id])
        
        return api_response('false','', 'success','',size_data,'',200)
    
class getlotPlanData(APIView) :
     
    def post(self,request) :

        postdata = request.data
        
        po_ids_list =  list(map(int, postdata['po_ids'].split(',')))

        return_data = {}

        qty_total = 0

        return_data['max_layer_no'] = get_max_lay_no(postdata['style_id'],postdata['fabric_id'],postdata['part_id'],postdata['gmt_color_id'])

        plyDet =  MesCuttingPlyMasModel.objects.get(plan_id=postdata['plan_id'],style_id=postdata['style_id'],gmt_color_id=postdata['gmt_color_id'], fabric_id=postdata['fabric_id'], part_id=postdata['part_id'])

        return_data['total_plies'] = plyDet.total_plies
        return_data['fab_req_qty'] = plyDet.fab_req_qty
        return_data['avg_cons'] = plyDet.avg_cons
        return_data['per_pcs_ply'] = plyDet.per_pcs_ply
    
        query  = "select size_id, sum(qty) as qty, sum(qty) as cut_ord_qty from cbr_po_sizewise where po_id IN %s and color_id = %s group by size_id;"
 
        qty_details = list(RawQueryService.fetch_all(query, [tuple(po_ids_list), postdata['gmt_color_id']]))

        for qt in qty_details :

            qty_total += qt['cut_ord_qty']

        total = {}
        total['size_name'] = "Total"
        qty_details.append({ 'size_id' : None , 'qty' : qty_total , 'cut_ord_qty' : qty_total})

        for qtd in qty_details :
            qtd['perc'] = round(qtd['cut_ord_qty'] / qty_total * 100,2)

        return_data['qty_details'] = qty_details

        return_data['header_sizes'] = get_header_sizes(postdata['po_ids'],postdata['gmt_color_id'])

        MarkerQ  = "select * from (select id as marker_id, marker_name, total as marker_qty from mes_cutting_marker_det where marker_mas_id = (select id as marker_mas_id from mes_cutting_marker_mas where style_id = %s and gmt_color_id = %s))mk left join (select pli_perc, marker_id from mes_cutting_ply_det where ply_mas_id = %s)pl on mk.marker_id = pl.marker_id;"
 
        return_data['marker_list'] = list(RawQueryService.fetch_all(MarkerQ, [postdata['style_id'], postdata['gmt_color_id'], plyDet.id]))

        for marker in return_data['marker_list'] :

            SizeQ = "select size_id, qty as marker_qty from mes_cutting_marker_sizes where marker_id = %s;"

            size_list = list(RawQueryService.fetch_all(SizeQ, [marker['marker_id']]))

            total = {}
            total['size_name'] = "Total"
            size_list.append({'marker_qty' : 0})
            
            marker['size_list'] = size_list

        return api_response('false','', 'success','',return_data,'',200)


class SaveLotPlan(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            if ndata.get('id') :                
                
                marker_mas_id = ndata['id']
                instance = MesCuttingLotPlanMas.objects.get(id=marker_mas_id)
                serializer = MesCuttinglotPlanMasSerializer(instance, data=ndata)

                if serializer.is_valid():
                    serializer.save()        
                    return api_response('true', '', 'success','Plies updated', '' ,'',200)
                            
                else :                
                    return api_response('false','', 'error','', serializer.errors,'',500)  
            else :              
                   
                serializer = MesCuttinglotPlanMasSerializer(data=ndata)

                if serializer.is_valid():

                    serializer.save()    

                    return api_response('true', '', 'success','Lot plan created', serializer.data['lot_plan_no'] ,'',200)
                else :
                                        
                    return api_response('true', '', 'success',serializer.errors, '' ,'',500)
        else :            
            return api_response('false','', 'error','',ndata,'',500)
        
class getLotPlanList(APIView):

    def post(self, request):

        queryset = MesCuttingLotPlanMas.objects.select_related('style_id','plan_id','part', 'gmt_color_id', 'fabric_id', 'fabric_color_id').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        print(queryset.first().style_id)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesCuttingLotPlannSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
class getLotPlan(APIView):

    def get(self, request, pk):

        queryset = MesCuttingLotPlanMas.objects.get(pk=pk)

        serializer = MesCuttingLotPlanMasGetSerializer(queryset)

        return api_response('false', '', '','', serializer.data,'',200)

class getLayList(APIView):

    def post(self, request):
# 'part',
        queryset = MesCuttingLayEntryMasModel.objects.select_related('style_id','plan_id', 'gmt_color_id', 'fabric_id', 'fabric_color_id').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        print(queryset.first().style_id)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesCuttingBundleNumberListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    

class getLayEntry(APIView):

    def get(self, request, pk):

        queryset = MesCuttingLayEntryMasModel.objects.get(pk=pk)

        serializer = MesCuttingLayEntryGetSerializer(queryset)

        return api_response('false', '', '','', serializer.data,'',200)
    

class saveBundling(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

        if ndata.get('id'):

            if ndata['piece_per_bundle'] != '1':
                
                for size in ndata['size_list']:

                    for bundle in size['bundle_list']:

                        row = {
                            "location_id": 1,
                            "lay_id": ndata['lot_plan_lay_id'],
                            "barcode_id": bundle['bundle_no'],
                            "piece_count": bundle['bundle_qty'],
                            "fabric_color_id": ndata['fabric_color_id'],
                            "fabric_id": ndata['fabric_id'],
                            "gmt_color_id": ndata['gmt_color_id'],
                            "part_id": ndata['part_id'],
                            "plan_id": ndata['plan_id'],
                            "style_id": ndata['style_id'],
                            "created_by": ndata['created_by'],
                            "updated_by": ndata['updated_by'],
                            "piece_list": bundle['piece_list'],
                            "size_id": size['size_id'],
                        }

                        serializer = CutBundleStkSaveSerializer(data=row)
                        serializer.is_valid(raise_exception=True)
                        serializer.save()


              
                obj = MesCuttingLayEntryMasModel.objects.get(id=ndata['id'])
                obj.piece_per_bundle = ndata['piece_per_bundle']
                obj.bundling_completed = True

                obj.save(update_fields=['piece_per_bundle', 'bundling_completed'])

                return api_response(
                    'true', '', 'success',
                    'Bundle Generated', '', serializer.data['id'], 200
                )

            return api_response(
                'true', '', 'success',
                'Bundle Generated', '', '', 200
            )
            
        else :            
            return api_response('false','', 'error','',ndata,'',500)
        

class getBundleList(APIView) :

    def get(self, request, lay_id) :
        
        RawData = MesCutBundleStkModel.objects.select_related(
        'style_id').filter(lay_id = lay_id)
        
        serializer = CutBundleStkSerializer(RawData, many=True)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    

class getLayListForRecSm(APIView):

    def post(self, request):
# 'part',
        queryset = MesCuttingLayEntryMasModel.objects.select_related('style_id','plan_id', 'gmt_color_id', 'fabric_id', 'fabric_color_id').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))


        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        print(queryset.first().style_id)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesCuttingBundleNumberListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    


class SaveBundleData(APIView) :
    
    def post(self, request, barcode_id) :    

        bundleData = MesCutBundleStkModel.objects.filter(barcode_id=barcode_id).first()

        if not bundleData:
            return api_response('true', '', 'error', 'Invalid Barcode', barcode_id, '', 404)

        if bundleData.sm_received == 1:
            return api_response('true', '', 'error', 'Bundle Already scanned', barcode_id, '', 200)

        bundleData.sm_received = 1
        bundleData.save()

        return api_response('true', '', 'success', 'Bundle scanned', barcode_id, '', 200)
        
class getSuperMarkerketRec(APIView):

    def get(self, request, pk):

        queryset = MesCuttingLayEntryMasModel.objects.get(pk=pk)

        serializer = MesCuttingRecSmGetSerializer(queryset)

        return api_response('false', '', '','', serializer.data,'',200)
    
class getBundleStkDetData(APIView) :
     
    def post(self,request) :

        postdata = request.data      

        return_data = {}

        qty_total = 0

        postdata['style_id']
        postdata['part_id']
        postdata['gmt_color_id']
                   
    
        query  = "select id as bundle_stk_id,lay_id,'lay1' as lay_name,bundle_no,size_id,piece_count,'S' as size from mes_cut_bundle_stk where style_id = %s and gmt_color_id = %s and part_id = %s;"
 
        return_data = list(RawQueryService.fetch_all(query, [postdata['style_id'], postdata['gmt_color_id'], postdata['part_id']]))     
    
        return api_response('false','', 'success','',return_data,'',200)