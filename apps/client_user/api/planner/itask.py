
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from core.mixins.user_mixin import UserMixin
from django.utils import timezone
from apps.client_user.services.raw_query_service import RawQueryService
import json

from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateActivity
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel

from apps.client_user.serializers.planner.pl_instant_template import  PlInstantTemplateActivitySerializer
from apps.client_user.serializers.planner.pl_instant_task import  InstantTaskMasSerializer
from apps.client_user.serializers.planner.pl_instant_task import  InstantTaskMasListSerializer, InstantTaskMasListAppSerializer

from apps.client_user.services.instant_task_service import  update_task_status

from core.services.api_response import api_response
from apps.client_user.services.instant_task_service import get_max_task_no

class GetInstantTmpData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, template_mas_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlInstantTemplateActivity.objects.select_related(
        'activity').filter(template_mas_id = template_mas_id, tenant_id = tenant_id).order_by('sequence')
        
        serializer = PlInstantTemplateActivitySerializer(RawData, many=True)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    


class SaveInstantTask(APIView, UserMixin) :
    
    def post(self, request) :     
        
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)
            
            ndata['tenant'] = tenant_id
            ndata['instant_no'] = get_max_task_no()

            if ndata.get('id') :                
                
                id = ndata['id']
                instance = PlInstantTaskMasModel.objects.get(id=id)
                serializer = InstantTaskMasSerializer(instance, data=ndata)

                if serializer.is_valid():
                    serializer.save()        
                    return api_response('true', '', 'success','Plan updated', '' ,'',200)
                            
                else :                
                    return api_response('false','', 'error','', serializer.errors,'',500)  
            else :        
                        
                serializer = InstantTaskMasSerializer(data=ndata)

                if serializer.is_valid():

                    serializer.save()   

                    return api_response('true', '', 'success','plan created', serializer.data['instant_no'] ,'',200)
                else :
                                        
                    return api_response('true', '', 'success',serializer.errors, '' ,'',500)
            

class getInstantTaskList(APIView):

    def post(self, request):

        queryset = PlInstantTaskMasModel.objects.select_related('team', 'buyer', 'instant_style', 'template').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = InstantTaskMasListSerializer(result_page, many=True)
        
        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    

class GetInstantMasData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlInstantTaskMasModel.objects.select_related(
        'team','buyer', 'instant_style', 'template').get(id = id, tenant_id = tenant_id)
        
        serializer = InstantTaskMasSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    
class DeleteItaskData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        PlInstantTaskMasModel.objects.filter(id=id).delete()
        
        return api_response('true','', 'success','Task Deleted', '','',200)
    
class getInstantTaskListApp(APIView):

    def post(self, request):

        queryset = PlInstantTaskMasModel.objects.select_related('team', 'buyer', 'instant_style', 'template').all().order_by('id')
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = InstantTaskMasListAppSerializer(result_page, many=True)
        
        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class UpdateApp(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, plan_id, value):

        print(value)

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        if value == 1 :

            instant_mas = PlInstantTaskMasModel.objects.get(pk=plan_id)

            PlInstantTaskMasModel.objects.filter(id=plan_id).update(approved=1)

            query = "select instant_mas_id, step, user_id, activity_id,(select activity_behavior from activity_mas where id = pl_instant_task_det.activity_id) as activity_behavior, plan_st_date, plan_end_date, eligible_user_id from pl_instant_task_det where instant_mas_id = %s;"

            data = RawQueryService.fetch_all(query, [plan_id])
            
            saved_ids = {}

            for index, dt in enumerate(data):

                if dt['activity_behavior'] == 'normal' :
                    dt['src_activity_id'] = dt['activity_id']

                if dt['activity_behavior'] == 'internal_issue' :
                    dt['src_activity_id'] = dt['activity_id']

                if dt['activity_behavior'] == 'internal_receipt' :
                    dt['src_activity_id'] = data[index - 1]['activity_id']

                dt['tenant_id'] = tenant_id

                obj = PlUserInstantDetModel.objects.create(instant_mas=instant_mas, **dt)
                
                update_task_status(obj.id); 
                
                saved_ids[dt['step']] = obj.id
            
            steps = list(saved_ids.keys())

            first_step_id = saved_ids[steps[0]]

            for i in range(0, len(steps), 2):
                if i + 1 < len(steps):
                    id1 = saved_ids[steps[i]]
                    id2 = saved_ids[steps[i + 1]]

                    PlUserInstantDetModel.objects.filter(id = id1).update(issue_entry_id = id2,qr_id = first_step_id)
                    PlUserInstantDetModel.objects.filter(id = id2).update(issue_entry_id = id1,qr_id = first_step_id)

            return api_response('true','', 'success','Instant Task Approved Successfully', '','',200)

        elif value == 3 :

            PlInstantTaskMasModel.objects.filter(id=plan_id).update(approved=0)
            PlUserInstantDetModel.objects.filter( instant_mas_id=plan_id).delete()
           
            return api_response('true','', 'success','Instant Task Reverted Successfully', '','',200)

        else:

            PlInstantTaskMasModel.objects.filter(id=plan_id).update(approved=2)
            PlUserInstantDetModel.objects.filter(instant_mas_id=plan_id).delete()
           
            return api_response('true','', 'success','Instant Task Rejected Successfully', '','',200)
