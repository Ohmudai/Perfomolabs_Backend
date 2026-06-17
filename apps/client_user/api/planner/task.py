
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from core.mixins.user_mixin import UserMixin
from django.utils import timezone
from apps.client_user.services.raw_query_service import RawQueryService
from apps.client_user.services.instant_task_service import update_all_task_status
import json
from django.db.models.functions import Coalesce
from django.db.models import Value
from apps.client_user.models.fabric.order_entry import CbrEntry

from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryDet
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.planner.pl_activity_rej_det import PlActivityRejDet
from apps.client_user.models.planner.pl_activity_entry import PlActivityEntry
from apps.client_user.models.planner.pl_plan_mas import PlPlanResponsibilityDet,PlPlanEntryDet,PlPlanEntryMas


from apps.client_user.serializers.planner.pl_instant_template import GetUserDataSerializer 
from apps.client_user.serializers.planner.pl_instant_task_cmp import UserMainTaskDetSerializer 

from apps.client_user.utils.task_helpers import (update_act_deviation_single,update_status_single, 
    check_and_update_pre_prod_completion,
    get_single_child_parent_chain,
)

from apps.client_user.services.task_service import  updation_for_rej_task

from core.services.api_response import api_response
from apps.client_user.services.instant_task_service import get_max_task_no, update_task_status, update_status_for_task

from django.db.models.expressions import RawSQL
from apps.client_user.utils.task_helpers import update_status_bulk,update_act_deviation_bulk

class GeMainTaskInfo(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request) 
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlanUserDet.objects.get(id = id, tenant_id = tenant_id)

        serializer = UserMainTaskDetSerializer(RawData)
        
        return api_response('false','', 'success','', serializer.data,'',200)

class saveActEntry(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request) 
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        post_data = request.data
        now = timezone.now()    

          
        activity_entry = PlActivityEntry(
            completed_date=post_data.get('completed_date'),
            status=post_data.get('status'),
            remarks=post_data.get('remarks'),
            activity_id=post_data.get('activity_id'),
            cbr_id=post_data.get('cbr_id'),
            trans_id=post_data.get('id'),
            tenant_id=tenant_id,
            created_time=now,
            updated_time=now,
            created_by=tenant_id,
            updated_by=tenant_id,
          
        )

        activity_entry.save()

        if post_data.get('status') == 'approved' :
            
            PlanUserDet.objects.filter(id=post_data.get('id')).update(act_end_date = post_data.get('completed_date'), completed = 1)
                    
            update_act_deviation_single(post_data.get('id'))
            update_status_single(post_data.get('id'))
            check_and_update_pre_prod_completion(post_data.get('cbr_id'), post_data.get('activity_id'), tenant_id)

        elif post_data.get('status') == 'rejected' : 

            updation_for_rej_task(activity_entry.id,post_data.get('activity_id'), post_data.get('cbr_id'),post_data.get('color_id'))
 

        
        return api_response('false','', 'success','', 'Entry Saved','',200)
    

class StartTaskViaQr(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        if post_data.get('from_entry') == 'normal' : 

            save_id = post_data.get('id')
            complete_date =   post_data.get('completed_date') if bool(post_data.get('completed_date')) else  timezone.now()

            preActData = PlanUserDet.objects.filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id= post_data.get('src_activity_id'), color_id= post_data.get('color_id') ).exclude(activity__type='sourcing' ).values( 'src_activity_id','act_st_date','act_end_date', 'activity__name')

            current_act_src_delay = PlPlanEntryDet.objects.values('source_delay').filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id =  post_data.get('activity_id')).first()
            
            some_src_not_started = False
            some_src_not_finished = False

            act_name  = ''
            
            for pre in preActData :

                if some_src_not_started == False and some_src_not_finished == False :
                        
                    if pre['act_st_date'] == None :

                        some_src_not_started = True
                        act_name = pre['activity__name']

                 
                    if pre['act_end_date'] == None and current_act_src_delay['source_delay'] == 0:

                        some_src_not_finished = True
                        act_name = pre['activity__name']
                else :
                    break

            if some_src_not_started == False and some_src_not_finished == False:
                
                if post_data.get('activity_type') == 'finish_only' : 

                    if post_data.get('activity_behavior') == 'internal_issue' :

                        PlanUserDet.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))

                        update_act_deviation_single(save_id)
                        update_status_single(save_id)
                        check_and_update_pre_prod_completion(post_data.get('cbr_id'), post_data.get('activity_id'), tenant_id)

                        PlanUserDet.objects.filter(id=post_data.get('issue_entry_id')).update(act_st_date = complete_date,qty = post_data.get('qty'))

                        update_act_deviation_single(post_data.get('issue_entry_id'))
                        update_status_single(post_data.get('issue_entry_id'))

                        return api_response('true','', 'success','Task Started', '','',200)
                    
                    else :

                        if post_data.get('act_st_date') == None :                        

                            PlanUserDet.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))
                            
                        else :
                            
                            PlanUserDet.objects.filter(id=save_id).update(act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))

                        
                        update_act_deviation_single(save_id)
                        update_status_single(save_id)
                        check_and_update_pre_prod_completion(post_data.get('cbr_id'), post_data.get('activity_id'), tenant_id)

                        return api_response('true','', 'success','Task Started', '','',200)

                else :

                    if post_data.get('activity_status') == 'need_start' :
                         
                        PlanUserDet.objects.filter(id=save_id).update(act_st_date = complete_date,  issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))
                        
                        update_act_deviation_single(save_id)
                        update_status_single(save_id)

                        return api_response('true','', 'success','Task Started', '','',200)

                    else :

                        PlanUserDet.objects.filter(id=save_id).update(act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))

                        update_act_deviation_single(save_id)
                        update_status_single(save_id)
                        check_and_update_pre_prod_completion(post_data.get('cbr_id'), post_data.get('activity_id'), tenant_id)

                        return api_response('true','', 'success','Task Started', '','',200)
                    
            else : 

                if some_src_not_started :

                    return api_response('true','', 'warning', f"{act_name} Not started", '','',200)

                else :

                    return api_response('true','', 'warning',f"{act_name} Not finished", '','',200)

        
        else : 
        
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
                    
                        update_task_status(save_id)
                        update_status_for_task(save_id);  
                    
                    else :
                        
                        PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1)
                        update_task_status(save_id)
                        update_status_for_task(save_id);  

                else :

                    if post_data.get('activity_status') == 'need_start' :
                        
                        PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = complete_date)
                        update_task_status(save_id)
                        update_status_for_task(save_id);  
                        
                    else :
                                                
                        PlUserInstantDetModel.objects.filter(id=save_id).update(act_end_date = complete_date, completed = 1)
                        update_task_status(save_id)
                        update_status_for_task(save_id);  

                        

                return api_response('true','', 'success','Done', '','',200)
        

        
class RejectTaskViaQr(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        if post_data.get('from_entry') == 'instant' :
        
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
                
                update_task_status(save_id)
                update_status_for_task(save_id);                                  

                return api_response('true','', 'success','Done', '','',200)
        else :

            preActData = PlanUserDet.objects.filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id= post_data.get('src_activity_id'), color_id= post_data.get('color_id') ).exclude( activity__type='sourcing' ).values( 'src_activity_id','act_st_date','act_end_date', 'activity__name')

            current_act_src_delay = PlPlanEntryDet.objects.values('source_delay').filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id =  post_data.get('activity_id')).first()
            
            some_src_not_started = False
            some_src_not_finished = False

            act_name  = ''
            
            for pre in preActData :

                if some_src_not_started == False and some_src_not_finished == False :
                        
                    if pre['act_st_date'] == None :

                        some_src_not_started = True
                
                    if pre['act_end_date'] == None and current_act_src_delay['source_delay'] == 0:

                        some_src_not_finished = True
                else :
                    break

            if some_src_not_started == False and some_src_not_finished == False :
                
                if post_data.get('activity_type') == 'finish_only' : 

                    updation_for_rej_task(post_data.get('id'),post_data.get('activity_id'), post_data.get('cbr_id'),post_data.get('color_id'))

                return api_response('true','', 'success','Done', '','',200)
            
            else : 

                if some_src_not_started :

                    return api_response('true','', 'warning', f"{act_name} Not started", '','',200)

                else :

                    return api_response('true','', 'warning',f"{act_name} Not finished", '','',200)


            


class GetUserForRes(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, res_id):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        
        queryset = PlUserConfigModel.objects.annotate(
            found=RawSQL("FIND_IN_SET(%s, res_ids)", (res_id,))
        ).filter(found__gt=0, tenant_id = tenant_id)

        serializer = GetUserDataSerializer(queryset, many=True)

        return api_response('false','', '','', serializer.data,'',200)
    

class UpdateTasksInScheduler(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response(
                'false', 1, 'error',
                'Tenant identification failed', '', ''
            )

        try:
            # Get all plan entries       

            plan_mas_list = PlPlanEntryMas.objects.filter(
                tenant_id=tenant_id,
                cbr_id__in=CbrEntry.objects.annotate(
                    completed_val=Coalesce('completed', Value(0))
                ).filter(
                    completed_val=0
                ).values_list('id', flat=True)
            )

            for plan in plan_mas_list:
                update_status_bulk(plan.id)
                update_act_deviation_bulk(plan.id)

            return api_response(
                'true',
                0,
                'success',
                'Tasks updated successfully',
                '',
                '',
                200
            )

        except Exception as e:
            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                '',
                500
            )
        
class UpdateInstantActivityStatus(APIView, UserMixin):

    permission_classes = []
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response(
                'false',
                1,
                'error',
                'Tenant identification failed',
                '',
                ''
            )

        try:

            update_all_task_status(tenant_id)

            return api_response(
                'true',
                0,
                'success',
                'Instant activity statuses updated successfully',
                '',
                '',
                200
            )

        except Exception as e:
            return api_response(
                'false',
                1,
                'error',
                str(e),
                '',
                '',
                500
            )