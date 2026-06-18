from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from apps.client_user.models.planner.pl_sample_cost import PlSamplePcCostEntry
from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.serializers.planner.pl_sample_cost import PlSamplePcCostEntrySerializer
import json
from django.db.models import Prefetch
from apps.client_user.services.raw_query_service import RawQueryService
from django.db.models.functions import Coalesce
from django.db.models import Value
from datetime import date
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

from apps.client_user.serializers.planner.pl_task_mas_list import TaskMasListSerializer
from apps.client_user.serializers.planner.pl_plan import TaskCompletionSerializer

from apps.client_user.services.instant_task_service import  update_task_status, update_issue_entry_id, get_color_css


from apps.client_user.utils.task_helpers import (
    update_act_deviation_single,
    update_status_single,
    check_and_update_pre_prod_completion,
    get_single_child_parent_chain,
)


class getTaskMasList(APIView, UserMixin):

    def post(self, request):
          
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        queryset = PlPlanEntryMas.objects.filter(tenant_id = tenant_id).order_by('id')

        post_data = request.data
        
        filter_form = post_data.get('filter_form')

        if filter_form:

            if(filter_form.get('cbr_id')) :                     
                queryset = queryset.filter(Q(cbr = filter_form.get('cbr_id')) )

            if(filter_form.get('merchant_id')) :                     
                queryset = queryset.filter(cbr__merchant = filter_form.get('merchant_id') )

            if(filter_form.get('buyer_id')) :                     
                queryset = queryset.filter(cbr__buyer = filter_form.get('buyer_id')) 

            if(filter_form.get('mm_id')) :                     
                queryset = queryset.filter(cbr__mm = filter_form.get('mm_id'))

            if(filter_form.get('buyer_style_no')) :                     
                queryset = queryset.filter(cbr__buyer_style = filter_form.get('buyer_style_no'))

            if(filter_form.get('plan_status')) :   

                if filter_form.get('plan_status') == 'hand_overed':

                    queryset = queryset.exclude(pre_prod_cmplted = None)

                else : 

                    queryset = queryset.filter(pre_prod_cmplted = None)

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = TaskMasListSerializer(result_page, many=True)
        
        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class GetPlanCompData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlPlanEntryMas.objects.select_related(
        'cbr','template').get(id = id, tenant_id = tenant_id)
        
        serializer = TaskCompletionSerializer(RawData)
        
        
        return api_response('false','', 'success','', serializer.data,'',200)
    

class GetActivityInfoAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, save_ud):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        # Get project config users  Hard Coded
        # courier_user          = ProjectConfig.get_project_courier_user(tenant_id)
        # file_hand_over_person = ProjectConfig.get_project_file_handover_user(tenant_id)
        # grey_booking_person   = ProjectConfig.get_project_grey_booking_user(tenant_id)
        # trims_req_receiver    = ProjectConfig.get_project_trims_req_receiver(tenant_id)

        courier_user = 22
        file_hand_over_person = 22
        grey_booking_person = 22
        trims_req_receiver = 22

        # Get base activity behavior
        try:
            act_behavior = (
                PlanUserDet.objects
                .annotate(color_id_safe=Coalesce('color_id', Value(0)))
                .values('id', 'color_id_safe', 'user_id', 'activity_behavior', 'completed', 'issue_entry_id')
                .get(id=save_ud)
            )
        except PlanUserDet.DoesNotExist:
            return api_response('false', 1, 'error', 'Activity not found', '', '')

        # Fetch activity detail based on behavior and completion
        if act_behavior['activity_behavior'] == 'internal_issue' and act_behavior['completed'] == '1':
            activity_detail = RawQueryService.fetch_one("""
                SELECT id, ifnull(color_id,0) as color_id, plan_mas_id, cbr_id, user_id, activity_id,
                       src_activity_id, activity_behavior, plan_st_date, plan_end_date,
                       act_st_date, act_end_date, completed,  activity_type
                FROM pl_plan_user_det
                WHERE id = %s AND ifnull(color_id,0) = %s
            """, [act_behavior['issue_entry_id'], act_behavior['color_id_safe']])
        else:
            activity_detail = RawQueryService.fetch_one("""
                SELECT id, ifnull(color_id,0) as color_id, plan_mas_id, cbr_id, user_id, activity_id,
                       src_activity_id, activity_behavior, plan_st_date, plan_end_date,
                       act_st_date, act_end_date, completed,  activity_type
                FROM pl_plan_user_det
                WHERE id = %s AND ifnull(color_id,0) = %s
            """, [save_ud, act_behavior['color_id_safe']])

        if not activity_detail or not activity_detail.get('user_id'):
            return api_response('false', 1, 'error', 'Activity detail not found', '', '')

        behavior = activity_detail['activity_behavior']

        # Determine eligible_user and issue_entry_id based on behavior
        if behavior == 'normal':
            activity_detail['issue_entry_id'] = act_behavior['issue_entry_id']
            activity_detail['eligible_user']  = courier_user

        elif behavior == 'internal_issue':
            rec_user_data = RawQueryService.fetch_one("""
                SELECT id, id AS issue_entry_id, plan_mas_id, cbr_id, user_id, activity_id,
                       src_activity_id, activity_behavior, plan_st_date, plan_end_date,
                       act_st_date, act_end_date, completed
                FROM pl_plan_user_det
                WHERE plan_mas_id = %s
                  AND src_activity_id = %s
                  AND color_id = %s
                  AND activity_behavior = 'internal_receipt'
            """, [activity_detail['plan_mas_id'], activity_detail['activity_id'], activity_detail['color_id']])

            if rec_user_data:
                activity_detail['eligible_user']  = rec_user_data['user_id']
                activity_detail['issue_entry_id'] = rec_user_data['issue_entry_id']
            else:
                activity_id = str(activity_detail['activity_id'])
                if activity_id == '24':
                    activity_detail['eligible_user']  = file_hand_over_person
                    activity_detail['issue_entry_id'] = act_behavior['id']
                elif activity_id == '7':
                    activity_detail['eligible_user']  = grey_booking_person
                    activity_detail['issue_entry_id'] = act_behavior['id']
                elif activity_id == '52':
                    activity_detail['eligible_user']  = trims_req_receiver
                    activity_detail['issue_entry_id'] = act_behavior['id']
                else:
                    activity_detail['eligible_user']  = act_behavior['user_id']
                    activity_detail['issue_entry_id'] = act_behavior['id']

        else:
            # internal_receipt or other behaviors
            color_check = RawQueryService.fetch_one(
                "SELECT clr_wise_activity AS color_check FROM activity_mas WHERE id = %s",
                [activity_detail['src_activity_id']]
            )
            is_color_wise = color_check and str(color_check['color_check']) == '1'

            if is_color_wise:
                issue_user_data = RawQueryService.fetch_one("""
                    SELECT id, id AS issue_entry_id, plan_mas_id, cbr_id, user_id, activity_id,
                           src_activity_id, activity_behavior, plan_st_date, plan_end_date,
                           act_st_date, act_end_date, completed
                    FROM pl_plan_user_det
                    WHERE plan_mas_id = %s AND activity_id = %s AND color_id = %s
                """, [activity_detail['plan_mas_id'], activity_detail['src_activity_id'], activity_detail['color_id']])
            else:
                issue_user_data = RawQueryService.fetch_one("""
                    SELECT id, id AS issue_entry_id, plan_mas_id, cbr_id, user_id, activity_id,
                           src_activity_id, activity_behavior, plan_st_date, plan_end_date,
                           act_st_date, act_end_date, completed
                    FROM pl_plan_user_det
                    WHERE plan_mas_id = %s AND activity_id = %s
                """, [activity_detail['plan_mas_id'], activity_detail['src_activity_id']])

            if issue_user_data:
                activity_detail['eligible_user']  = issue_user_data['user_id']
                activity_detail['issue_entry_id'] = issue_user_data['issue_entry_id']

        # CBR details
        cbr_det = RawQueryService.fetch_one(
            "SELECT cbr_no, style_id FROM cbr_entry WHERE id = %s",
            [activity_detail['cbr_id']]
        )
        if cbr_det:
            style_name = RawQueryService.fetch_one(
                "SELECT name FROM order_style_no WHERE id = %s",
                [cbr_det['style_id']]
            )
            style = style_name['name'] if style_name else ''
            activity_detail['cbr_no'] = f"{style} / {cbr_det['cbr_no']}"

        # Eligible user display name
        activity_detail['user'] = ''
        if activity_detail.get('eligible_user'):
            user = RawQueryService.fetch_one(
                "SELECT username as  display_name FROM users WHERE user_id = %s",
                [activity_detail['eligible_user']]
            )
            activity_detail['user'] = user['display_name'] if user else ''

        # Activity status
        act_st_date = activity_detail.get('act_st_date')
        activity_detail['activity_status'] = (
            'need_start' if not act_st_date or str(act_st_date) == '0000-00-00' else 'need_finish'
        )

        # Activity master details
        activity_mas = RawQueryService.fetch_one(
            "SELECT name, responsible_id, approval, activity_behavior FROM activity_mas WHERE id = %s",
            [activity_detail['activity_id']]
        )
        activity_detail['activity_name']     = activity_mas['name'] if activity_mas else ''
        activity_detail['activity_approval'] = activity_mas['approval'] if activity_mas else ''
        activity_detail['from']              = 'normal'

        # Check qty_required_on_scan
        qty_row = RawQueryService.fetch_one(
            "SELECT GROUP_CONCAT(id) AS id FROM activity_mas WHERE qty_required_on_scan = 1",
            []
        )
        qty_ids = qty_row['id'].split(',') if qty_row and qty_row.get('id') else []
        activity_detail['qty_action'] = (
            'true' if str(activity_detail['activity_id']) in qty_ids else 'false'
        )

        # Completed date
        activity_detail['completed_date'] = date.today().strftime('%Y-%m-%d')

        # Activity min start date
        color_check_for_date = RawQueryService.fetch_one(
            "SELECT clr_wise_activity AS color_check FROM activity_mas WHERE id = %s",
            [activity_detail['src_activity_id']]
        )
        is_color_wise_date = color_check_for_date and str(color_check_for_date['color_check']) == '1'

        if not act_st_date or str(act_st_date) == '0000-00-00':
            if is_color_wise_date:
                min_date_row = RawQueryService.fetch_one("""
                    SELECT id, act_end_date, completed
                    FROM pl_plan_user_det
                    WHERE plan_mas_id = %s AND activity_id = %s AND color_id = %s
                """, [activity_detail['plan_mas_id'], activity_detail['src_activity_id'], activity_detail['color_id']])
            else:
                min_date_row = RawQueryService.fetch_one("""
                    SELECT id, act_end_date, completed
                    FROM pl_plan_user_det
                    WHERE plan_mas_id = %s AND activity_id = %s
                """, [activity_detail['plan_mas_id'], activity_detail['src_activity_id']])

            activity_detail['activity_min_start_date'] = min_date_row['act_end_date'] if min_date_row else None
        else:
            activity_detail['activity_min_start_date'] = act_st_date

        return api_response('false', 0, 'success', '', activity_detail, '')
    



class StartTaskAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenant_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data              = request.data
        save_ud           = data.get('id')
        plan_mas_id       = data.get('plan_mas_id')
        src_activity      = data.get('src_activity')
        color_id          = data.get('color_id')
        activity_id       = data.get('activity_id')
        activity_type     = data.get('activity_type')
        activity_behavior = data.get('activity_behavior')
        activity_status   = data.get('activity_status')
        issue_entry_id    = data.get('issue_entry_id')
        cbr_id            = data.get('cbr_id')
        qty               = data.get('qty', 0)
        completed_date    = data.get('completed_date', date.today().strftime('%Y-%m-%d'))

        # Check previous entries
        pre_act_data = RawQueryService.fetch_all("""
            SELECT src_activity_id, act_st_date, act_end_date
            FROM pl_plan_user_det
            WHERE plan_mas_id = %s
              AND activity_id = %s
              AND (SELECT type FROM activity_mas WHERE id = pl_plan_user_det.activity_id) != 'sourcing'
              AND color_id = %s
        """, [plan_mas_id, src_activity, color_id])

        current_act_src_delay = RawQueryService.fetch_one("""
            SELECT source_delay
            FROM pl_plan_entry_det
            WHERE plan_mas_id = %s AND activity_id = %s
        """, [plan_mas_id, activity_id])

        src_delay = str(current_act_src_delay['source_delay']) if current_act_src_delay else '0'

        source_name_row = RawQueryService.fetch_one(
            "SELECT name FROM activity_mas WHERE id = %s", [src_activity]
        )
        source_name = source_name_row['name'] if source_name_row else ''

        some_src_not_started  = False
        some_src_not_finished = False

        for pre in pre_act_data:
            if not some_src_not_started and not some_src_not_finished:
                if str(pre['act_st_date']) == '0000-00-00':
                    some_src_not_started = True
                if str(pre['act_end_date']) == '0000-00-00' and src_delay == '0':
                    some_src_not_finished = True
            else:
                break

        if some_src_not_started or some_src_not_finished:
            label = f"{source_name} - Not started" if some_src_not_started else f"{source_name} - Not finished"
            return api_response('true', 0, 'warn', label, '', '')

        if activity_type == 'finish_only':

            if activity_behavior == 'internal_issue':
                # Save issue entry
                PlanUserDet.objects.filter(id=save_ud).update(
                    act_st_date    = completed_date,
                    act_end_date   = completed_date,
                    completed      = 1,
                    issue_entry_id = issue_entry_id,
                    qty            = qty,
                )
                update_act_deviation_single(save_ud)
                update_status_single(save_ud)
                check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id)

                # Save receipt entry
                PlanUserDet.objects.filter(id=issue_entry_id).update(
                    act_st_date = completed_date,
                    qty         = qty,
                )
                update_act_deviation_single(issue_entry_id)
                update_status_single(issue_entry_id)

            else:
                # Receipt side
                act_st_date_row = PlanUserDet.objects.filter(id=save_ud).values('act_st_date').first()
                act_st_date     = str(act_st_date_row['act_st_date']) if act_st_date_row else '0000-00-00'

                if act_st_date == '0000-00-00':
                    PlanUserDet.objects.filter(id=save_ud).update(
                        act_st_date    = completed_date,
                        act_end_date   = completed_date,
                        completed      = 1,
                        issue_entry_id = issue_entry_id,
                        qty            = qty,
                    )
                else:
                    PlanUserDet.objects.filter(id=save_ud).update(
                        act_end_date   = completed_date,
                        completed      = 1,
                        issue_entry_id = issue_entry_id,
                        qty            = qty,
                    )

                update_act_deviation_single(save_ud)
                update_status_single(save_ud)
                check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id)

        else:
            if activity_status == 'need_start':
                PlanUserDet.objects.filter(id=save_ud).update(
                    act_st_date    = completed_date,
                    issue_entry_id = issue_entry_id,
                    qty            = qty,
                )
                update_act_deviation_single(save_ud)
                update_status_single(save_ud)

            else:
                act_st_date_row = PlanUserDet.objects.filter(id=save_ud).values('act_st_date').first()
                act_st_date     = str(act_st_date_row['act_st_date']) if act_st_date_row else '0000-00-00'

                if act_st_date == '0000-00-00':
                    PlanUserDet.objects.filter(id=save_ud).update(
                        act_st_date    = completed_date,
                        act_end_date   = completed_date,
                        completed      = 1,
                        issue_entry_id = issue_entry_id,
                        qty            = qty,
                    )
                else:
                    PlanUserDet.objects.filter(id=save_ud).update(
                        act_end_date   = completed_date,
                        completed      = 1,
                        issue_entry_id = issue_entry_id,
                        qty            = qty,
                    )

                update_act_deviation_single(save_ud)
                update_status_single(save_ud)
                check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id)

        return api_response('true', 0, 'success', 'Task Started', '', '')


class RejectTaskAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenant_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data          = request.data
        save_ud       = data.get('id')
        plan_mas_id   = data.get('plan_mas_id')
        src_activity  = data.get('src_activity')
        color_id      = data.get('color_id')
        activity_id   = data.get('activity_id')
        activity_type = data.get('activity_type')
        cbr_id        = data.get('cbr_id')

        # Check previous entries
        pre_act_data = RawQueryService.fetch_all("""
            SELECT src_activity_id, act_st_date, act_end_date
            FROM pl_plan_user_det
            WHERE plan_mas_id = %s
              AND activity_id = %s
              AND (SELECT type FROM activity_mas WHERE id = pl_plan_user_det.activity_id) != 'sourcing'
              AND color_id = %s
        """, [plan_mas_id, src_activity, color_id])

        current_act_src_delay = RawQueryService.fetch_one("""
            SELECT source_delay
            FROM pl_plan_entry_det
            WHERE plan_mas_id = %s AND activity_id = %s
        """, [plan_mas_id, activity_id])

        src_delay = str(current_act_src_delay['source_delay']) if current_act_src_delay else '0'

        source_name_row = RawQueryService.fetch_one(
            "SELECT name FROM activity_mas WHERE id = %s", [src_activity]
        )
        source_name = source_name_row['name'] if source_name_row else ''

        some_src_not_started  = False
        some_src_not_finished = False

        for pre in pre_act_data:
            if not some_src_not_started and not some_src_not_finished:
                if str(pre['act_st_date']) == '0000-00-00':
                    some_src_not_started = True
                if str(pre['act_end_date']) == '0000-00-00' and src_delay == '0':
                    some_src_not_finished = True
            else:
                break

        if some_src_not_started or some_src_not_finished:
            label = f"{source_name} - Not started" if some_src_not_started else f"{source_name} - Not finished"
            return api_response('true', 0, 'warn', label, '', '')

        if activity_type == 'finish_only':
            # Save activity rejection entry
            activity_entry    = ActivityEntry.objects.create(**{k: v for k, v in data.items()})
            new_entry_id      = activity_entry.id

            # Get single child parent chain
            single_child_chain = get_single_child_parent_chain(activity_id, cbr_id)
            single_child_chain.append(int(activity_id))

            placeholders = ','.join(str(int(i)) for i in single_child_chain)

            # Insert rejection history
            RawQueryService.execute(f"""
                INSERT INTO activity_rejection_det (
                    activity_entry_id, plan_mas_id, cbr_id, user_id, activity_id,
                    src_activity_id, color_id, activity_behavior, activity_type,
                    plan_st_date, plan_end_date, act_st_date, act_end_date,
                    completed, instant_task, created_time, updated_time,
                    created_by, updated_by, session_id
                )
                SELECT
                    %s, plan_mas_id, cbr_id, user_id, activity_id,
                    src_activity_id, color_id, activity_behavior, activity_type,
                    plan_st_date, plan_end_date, act_st_date, act_end_date,
                    completed, instant_task, created_time, updated_time,
                    created_by, updated_by, session_id
                FROM pl_plan_user_det
                WHERE cbr_id = %s
                  AND activity_id IN ({placeholders})
                  AND color_id = %s
            """, [new_entry_id, cbr_id, color_id])

            # Reset activity entries
            RawQueryService.execute(f"""
                UPDATE pl_plan_user_det
                SET act_st_date  = '0000-00-00',
                    act_end_date = '0000-00-00',
                    completed    = 0,
                    reject_cnt   = reject_cnt + 1
                WHERE cbr_id = %s
                  AND activity_id IN ({placeholders})
                  AND color_id = %s
            """, [cbr_id, color_id])

            # Update deviation and status for each reset entry
            plan_ids = RawQueryService.fetch_all(f"""
                SELECT id AS save_ud
                FROM pl_plan_user_det
                WHERE cbr_id = %s
                  AND activity_id IN ({placeholders})
                  AND color_id = %s
                ORDER BY id
            """, [cbr_id, color_id])

            for row in plan_ids:
                update_act_deviation_single(row['save_ud'])
                update_status_single(row['save_ud'])

        return api_response('true', 0, 'success', 'Task Rejected', '', '')