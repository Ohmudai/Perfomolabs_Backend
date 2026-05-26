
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
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel


from apps.client_user.serializers.planner.pl_instant_template import GetUserDataSerializer 

from apps.client_user.services.instant_task_service import  update_task_status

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
        
        if(post_data.get('from_entry') == 'normal') : 

            return True
        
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