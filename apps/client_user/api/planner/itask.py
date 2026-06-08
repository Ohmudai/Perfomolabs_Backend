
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
from apps.client_user.serializers.planner.pl_instant_task import  InstantTaskMasListSerializer, InstantTaskMasListAppSerializer, UserInstantTasksSerializer

from apps.client_user.serializers.planner.pl_instant_task_cmp import  InstantTaskCmpSerializer, UserTaskDetSerializer , InstantTaskDetSerializer, UserMainTaskDetSerializer

from apps.client_user.services.instant_task_service import  update_task_status, update_issue_entry_id, get_color_css

from core.services.api_response import api_response
from apps.client_user.services.instant_task_service import get_max_task_no

from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet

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

            query = "select instant_mas_id, step, user_id, activity_id,(select activity_behavior from activity_mas where id = pl_instant_task_det.activity_id) as activity_behavior,(select activity_type from activity_mas where id = pl_instant_task_det.activity_id) as activity_type, plan_st_date, plan_end_date, eligible_user_id from pl_instant_task_det where instant_mas_id = %s;"

            data = RawQueryService.fetch_all(query, [plan_id])
            
            for index, dt in enumerate(data):
                if index == 0 :
                     dt['src_activity_id'] = dt['activity_id']
                else :
                    dt['src_activity_id'] = data[index - 1]['activity_id']

                dt['tenant_id'] = tenant_id

                obj = PlUserInstantDetModel.objects.create(instant_mas=instant_mas, **dt)
                
                update_task_status(obj.id);                 
                update_issue_entry_id(obj.id);                 

            return api_response('true','', 'success','Instant Task Approved Successfully', '','',200)

        elif value == 3 :

            PlInstantTaskMasModel.objects.filter(id=plan_id).update(approved=0)
            PlUserInstantDetModel.objects.filter( instant_mas_id=plan_id).delete()
           
            return api_response('true','', 'success','Instant Task Reverted Successfully', '','',200)

        else:

            PlInstantTaskMasModel.objects.filter(id=plan_id).update(approved=2)
            PlUserInstantDetModel.objects.filter(instant_mas_id=plan_id).delete()
           
            return api_response('true','', 'success','Instant Task Rejected Successfully', '','',200)


class GetInstantMasCompData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlInstantTaskMasModel.objects.select_related(
        'team','buyer', 'instant_style', 'template').get(id = id, tenant_id = tenant_id)
        
        serializer = InstantTaskCmpSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    

    
class getActivityInfo(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id,type):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlUserInstantDetModel.objects.select_related(
        'activity','eligible_user', 'instant_mas', 'src_activity').get(id = id, tenant_id = tenant_id)
        
        serializer = UserTaskDetSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    

class StartITask(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        save_id = post_data.get('id')
        complete_date = timezone.now()

        some_src_not_finished = False
        src_act_name = False

        if post_data.get('step') != 1 :

            query = "select src_activity_id ,(select name from activity_mas where id = pl_user_instant_det.activity_id) as activity_name, act_st_date, act_end_date from pl_user_instant_det where instant_mas_id = %s and activity_id = %s and (select type from activity_mas where id = pl_user_instant_det.activity_id) != 'sourcing' and completed = %s;"

            preActData = RawQueryService.fetch_all(query, [post_data.get('instant_mas_id'), post_data.get('src_activity_id'),0])

            for pre in preActData :

                if some_src_not_finished == False :

                    if pre['act_end_date'] == None :

                        some_src_not_finished = True
                        src_act_name = pre['activity_name']

        if some_src_not_finished :
            
            return api_response('true','', 'warning', src_act_name + ' not Closed', '','',200)
        
        else :

            
            if post_data.get('activity_type') == 'finish_only' : 

                if post_data.get('activity_behavior') == 'internal_issue' :

                    PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1)

                    PlUserInstantDetModel.objects.filter(issue_entry_id=save_id).update(act_st_date = complete_date)
                  
                    update_task_status(save_id);  
                
                else :
                    
                    PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1)
                    

            return api_response('true','', 'success','Done', '','',200)
class RejectITask(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        save_id = post_data.get('id')
        reject_cnt = post_data.get('reject_cnt')
        complete_date = timezone.now()

        some_src_not_finished = False
        src_act_name = False

        if post_data.get('step') != 1 :

            query = "select src_activity_id ,(select name from activity_mas where id = pl_user_instant_det.activity_id) as activity_name, act_st_date, act_end_date from pl_user_instant_det where instant_mas_id = %s and activity_id = %s and (select type from activity_mas where id = pl_user_instant_det.activity_id) != 'sourcing' and completed = %s;"

            preActData = RawQueryService.fetch_all(query, [post_data.get('instant_mas_id'), post_data.get('src_activity_id'),0])

            for pre in preActData :

                if some_src_not_finished == False :

                    if pre['act_end_date'] == None :

                        some_src_not_finished = True
                        src_act_name = pre['activity_name']

        if some_src_not_finished :
            
            return api_response('true','', 'warning', src_act_name + ' not Closed', '','',200)
        
        else :

            PlUserInstantDetModel.objects.filter(issue_entry_id=save_id).update(act_st_date = None, act_end_date = None, completed = 0)

            PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = None , reject_cnt = reject_cnt + 1)
            
            update_task_status(save_id);                                  

            return api_response('true','', 'success','Done', '','',200)
        

class GetTaskInfo(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlUserInstantDetModel.objects.get(id = id, tenant_id = tenant_id)

        serializer = InstantTaskDetSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)
    

class UpdateITask(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        save_id = post_data.get('id')
        remarks = post_data.get('remarks')
        cc_no = post_data.get('cc_no')
        buyer_status = post_data.get('buyer_status')
        complete_date = timezone.now()


        if post_data.get('status') != 'rejected' :
            
            PlInstantTaskMasModel.objects.filter(id=post_data.get('instant_mas_id')).update(completed = 1, remarks = remarks, cc_no = cc_no, buyer_status = buyer_status)

            PlUserInstantDetModel.objects.filter(id=save_id).update(act_end_date = complete_date,act_st_date = complete_date, completed = 1)

        else : 
            
            PlInstantTaskMasModel.objects.filter(id=post_data.get('instant_mas_id')).update(completed = 1, remarks = remarks,  buyer_status = buyer_status)

            PlUserInstantDetModel.objects.filter(issue_entry_id=save_id).update(act_end_date = complete_date,act_st_date = complete_date, completed = 1, reject_cnt = 1)            

    
        return api_response('true','', 'success','Task updated', '','',200)

class ListUserInstantTasks(APIView):

    def post(self, request):

        queryset = PlUserInstantDetModel.objects.all().order_by('id').filter(completed=0)
        
        search =  request.POST.get('search')

        if search:
            queryset = queryset.filter(Q(grn_no__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = UserInstantTasksSerializer(result_page, many=True)

        for dt in serializer.data : 

            dt['status_css'] = get_color_css(dt['status'])
        
        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    


class GetQrData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        current_user_id, error = self.get_current_user(request)

        post_data = request.data
        info = post_data.get('id').split('/')

        id = info[0]
        qr_type = info[1]

        try:
            manual_close = bool(info[2])
        except (IndexError, TypeError):
            manual_close = False


        return_data = {}

        if qr_type == 'normal' :

            actBehavior = PlanUserDet.objects.filter(id=id).first()


            if actBehavior.activity_behavior == 'internal_issue' and actBehavior.completed == 1 :

                activity_detail = PlanUserDet.objects.filter(id = actBehavior.issue_entry_id, color_id = actBehavior.color_id).first()

            else :

                activity_detail = PlanUserDet.objects.filter(id = id, color_id = actBehavior.color_id).first()

            if current_user_id != activity_detail.eligible_user.user_id and manual_close == False:
                
                return api_response('true','', 'warning','You are not allowed to scan this !!!','','',200)
            


            if activity_detail.user_id :

                task_owner = ''

                if activity_detail.activity_behavior == 'normal' :

                    activity_detail.issue_entry_id = actBehavior.issue_entry_id

                elif activity_detail.activity_behavior == 'internal_issue'  : 

                    rec_user_data = PlanUserDet.objects.filter(plan_mas_id = activity_detail.plan_mas_id, src_activity = activity_detail.activity_id, color_id = actBehavior.color_id).first()

                    if rec_user_data.id :
                        
                        activity_detail.issue_entry_id = rec_user_data.id


                elif activity_detail.activity_behavior == 'internal_receipt'  :

                    issue_user_data = PlanUserDet.objects.filter(plan_mas_id = activity_detail.plan_mas_id, activity = activity_detail.src_activity, color_id = actBehavior.color_id).first()

                    if issue_user_data.id :
                                            
                        activity_detail.issue_entry_id = issue_user_data.issue_entry_id

            serializer = UserMainTaskDetSerializer(activity_detail)

            data = serializer.data
            data['from_entry'] = 'normal'
            
            return api_response('false','', 'success','',data,'',200)

        else :

            current_task_info = PlUserInstantDetModel.objects.get(id=id)
            
            if(current_user_id != current_task_info.eligible_user_id) :
                
                return api_response('true','', 'warning','You are not allowed to scan this !!!', '','',200)
            
            else :
                serializer =  InstantTaskDetSerializer(current_task_info)

                data = serializer.data

                data['activity_status'] = (
                    'need_start'
                    if data.get('act_st_date') is None
                    else 'need_finish'
                )

                data['from_entry'] = 'instant'

        
            return api_response('false','', 'success','',data,'',200)