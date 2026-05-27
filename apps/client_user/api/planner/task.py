
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from core.mixins.user_mixin import UserMixin
from django.utils import timezone
from apps.client_user.services.raw_query_service import RawQueryService
import json

from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryDet
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.planner.pl_activity_rej_det import PlActivityRejDet


from apps.client_user.serializers.planner.pl_instant_template import GetUserDataSerializer 

from apps.client_user.services.instant_task_service import  update_task_status
from apps.client_user.services.task_service import  get_parent_chain

from core.services.api_response import api_response
from apps.client_user.services.instant_task_service import get_max_task_no

from django.db.models.expressions import RawSQL

class StartTaskViaQr(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):

        post_data = request.data

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        if post_data.get('from_entry') == 'normal' : 

            complete_date = timezone.now()

            query = "select src_activity ,  act_st_date, act_end_date from plan_user_det where plan_mas_id = %s and activity_id = %s and (select type from activity_mas where id = plan_user_det.activity_id) != 'sourcing' and color_id = %s"

            preActData = RawQueryService.fetch_all(query, [post_data.get('plan_mas_id'), post_data.get('src_activity_id'),post_data.get('color_id')])

            current_act_src_delay = PlPlanEntryDet.objects.values('source_delay').filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id =  post_data.get('activity_id')).first()

            
            some_src_not_started = False
            some_src_not_finished = False
            
            for pre in preActData :

                if some_src_not_started == False and some_src_not_finished == False :
                        
                    if pre['act_st_date'] == None :

                        some_src_not_started = True
                
                    if pre['act_end_date'] == None and current_act_src_delay['source_delay'] == '0':

                        some_src_not_finished = True
                else :
                    break

            if some_src_not_started == False and some_src_not_finished == False :
                
                if post_data.get('activity_type') == 'finish_only' : 

                    if post_data.get('activity_behavior') == 'internal_issue' :

                        PlanUserDet.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))

                        PlanUserDet.objects.filter(id=post_data.get('issue_entry_id')).update(act_st_date = complete_date,qty = post_data.get('qty'))

                        
                        return api_response('true','', 'success','Tasl Started', '','',200)
                    
                    else :

                        PlanUserDet.objects.filter(id=save_id).update(act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))
                        
                        api_response('true','', 'success','Tasl Started', '','',200)

                else :

                    if post_data.get('activity_behavior') == 'need_start' :
                         
                        PlanUserDet.objects.filter(id=save_id).update(act_st_date = complete_date,  issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))
                        
                        return api_response('true','', 'success','Tasl Started', '','',200)

                    else :

                        PlanUserDet.objects.filter(id=save_id).update(act_end_date = complete_date, completed = 1, issue_entry_id = post_data.get('issue_entry_id'), qty = post_data.get('qty'))

                        
                        return api_response('true','', 'success','Tasl Started', '','',200)
        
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
                    
                        update_task_status(save_id);  
                    
                    else :
                        
                        PlUserInstantDetModel.objects.filter(id=save_id).update(act_st_date = complete_date, act_end_date = complete_date, completed = 1)
                        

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
                
                update_task_status(save_id);                                  

                return api_response('true','', 'success','Done', '','',200)
        else :

            query = "select src_activity ,  act_st_date, act_end_date from plan_user_det where plan_mas_id = %s and activity_id = %s and (select type from activity_mas where id = plan_user_det.activity_id) != 'sourcing' and color_id = %s"

            preActData = RawQueryService.fetch_all(query, [post_data.get('plan_mas_id'), post_data.get('src_activity_id'),post_data.get('color_id')])

            current_act_src_delay = PlPlanEntryDet.objects.values('source_delay').filter(plan_mas_id = post_data.get('plan_mas_id'), activity_id =  post_data.get('activity_id')).first()

            
            some_src_not_started = False
            some_src_not_finished = False
            
            for pre in preActData :

                if some_src_not_started == False and some_src_not_finished == False :
                        
                    if pre['act_st_date'] == None :

                        some_src_not_started = True
                
                    if pre['act_end_date'] == None and current_act_src_delay['source_delay'] == '0':

                        some_src_not_finished = True
                else :
                    break

            if some_src_not_started == False and some_src_not_finished == False :
                
                if post_data.get('activity_type') == 'finish_only' : 

                    single_child_chain = get_parent_chain(post_data.get('activity_id'), post_data.get('cbr_id'))

                    # Add current activity
                    single_child_chain.append(post_data.get('activity_id'))

                    # Get records from PlanUserDet
                    plan_users = PlanUserDet.objects.filter(
                        cbr_id = post_data.get('cbr_id'),
                        activity_id__in = single_child_chain,
                        color_id = post_data.get('color_id')
                    )

                    # Insert into ActivityRejectionDet
                    rejection_records = []

                    for obj in plan_users:
                        rejection_records.append( PlActivityRejDet(
                                activity_entry_id= post_data.get('id'),
                                plan_mas_id= obj.plan_mas_id,
                                cbr_id= obj.cbr_id,
                                user_id= obj.user_id,
                                activity_id= obj.activity_id,
                                src_activity= obj.src_activity,
                                color_id= obj.color_id,
                                activity_behavior = obj.activity_behavior,
                                activity_type = obj.activity_type,
                                plan_st_date = obj.plan_st_date,
                                plan_end_date=obj.plan_end_date,
                                act_st_date=obj.act_st_date,
                                act_end_date=obj.act_end_date,
                                completed=obj.completed,
                                instant_task=obj.instant_task,
                                created_time=obj.created_time,
                                updated_time=obj.updated_time,
                                created_by=obj.created_by,
                                updated_by=obj.updated_by,
                            )
                        )

                    PlActivityRejDet.objects.bulk_create(rejection_records)


                    # Update plan_user_det
                    PlanUserDet.objects.filter(
                        cbr_id=post_data.get('cbr_id'),
                        activity_id__in=single_child_chain,
                        color_id=post_data.get('color_id')
                    ).update(
                        act_st_date=None,
                        act_end_date=None,
                        completed=0,
                        reject_cnt=F('reject_cnt') + 1
                    )


                    # Get plan ids
                    plan_ids = list(
                        PlanUserDet.objects.filter(
                            cbr_id=post_data.get('cbr_id'),
                            activity_id__in=single_child_chain,
                            color_id=post_data.get('color_id')
                        )
                        .order_by('id')
                        .values('id')
                    )


                    # Get current task id
                    current_plan = PlanUserDet.objects.filter(
                        cbr_id=post_data.get('cbr_id'),
                        activity_id=post_data.get('activity_id'),
                        color_id=post_data.get('color_id')
                    ).first()


                    # # User replacement check
                    # if current_plan:

                    #     user_swap = UserReplaceDetails.objects.filter(
                    #         total_task_ids__contains=str(current_plan.id)
                    #     ).values(
                    #         'from_user_id',
                    #         'to_user_id'
                    #     ).annotate(
                    #         cnt=Count('id')
                    #     ).first()

                    #     if (
                    #         user_swap
                    #         and user_swap['cnt'] > 0
                    #         and user_swap['from_user_id']
                    #         and user_swap['to_user_id']
                    #     ):

                    #         PlanUserDet.objects.filter(
                    #             cbr_id=post_data.get('cbr_id'),
                    #             activity_id__in=single_child_chain,
                    #             color_id=post_data.get('color_id'),
                    #             user_id=user_swap['from_user_id']
                    #         ).update(
                    #             user_id=user_swap['to_user_id']
                    #         )

                    for pl in plan_ids :

                        print(pl)
                
                return api_response('true','', 'success','Done', '','',200)

            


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