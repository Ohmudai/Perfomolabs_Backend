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

class ListCbrEntryForActivityCompletionAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data

        cbr_id         = data.get('cbr_id')
        merchant_id    = data.get('merchant_id')
        buyer_id       = data.get('buyer_id')
        buyer_style_id = data.get('buyer_style_id')     
        completed      = data.get('completed')
        cmp_id         = data.get('cmp_id')
        mm_id          = data.get('mm_id')
        status         = data.get('status')
        limit          = int(data.get('limit', 30))
        offset         = int(data.get('offset', 0))

        qs = (
            CbrEntry.objects
            .select_related('mm', 'merchant', 'buyer', 'buyer_style', 'style', 'style_type',  'currency', 'cmp')
            .prefetch_related(
                Prefetch(
                    'plan_entries',
                    queryset=PlPlanEntryMas.objects.only('cbr_id', 'pre_prod_cmplted'),
                    to_attr='plan_entries_list'
                )
            )
            .filter(tenant_id=tenant_id, completed=0,plan_id__isnull=False)
            .exclude(plan_id=0)
        )

        # Optional filters — skip null/empty string values (mirrors PHP checks)
        if cbr_id and cbr_id != 'null':
            qs = qs.filter(id=cbr_id)
        if merchant_id and merchant_id != 'null':
            qs = qs.filter(merchant_id=merchant_id)
        if buyer_id and buyer_id != 'null':
            qs = qs.filter(buyer_id=buyer_id)
        if buyer_style_id and buyer_style_id != 'null':
            qs = qs.filter(buyer_style_id=buyer_style_id)      
        if completed and completed != 'null':
            qs = qs.filter(completed=completed)
        if cmp_id and cmp_id != 'null':
            qs = qs.filter(cmp_id=cmp_id)
        if mm_id and mm_id != 'null':
            qs = qs.filter(mm_id=mm_id)

        # Status filter maps to plan_entry_mas.pre_prod_cmplted via the LEFT JOIN
        if status and status != 'null':
            if status == '1':
                qs = qs.filter(plan_entries__pre_prod_cmplted=1)
            elif status == '2':
                qs = qs.filter(plan_entries__pre_prod_cmplted=0)

        qs = qs.order_by('-id')

        total_count = qs.count()

        entries = qs[offset: offset + limit]

        result = []
        for entry in entries:
            ex_factory_date = (
                entry.revised_ex_factory_date
                if entry.revised_ex_factory_date and entry.revised_ex_factory_date != '0000-00-00'
                else entry.ex_factory_date
            )

            result.append({
                'id':                       entry.id,
                'cbr_no':                   entry.cbr_no,
                'allocate_type':            entry.allocate_type,
                'type':                     entry.type,
                'party_id':                 entry.party_id,
                'po_type':                  entry.po_type,
                'cmp_id':                   entry.cmp_id,
                'unit_name':                entry.cmp.name if entry.cmp_id else '',
                'mm_id':                    entry.mm_id,
                'marketing_manager':        entry.mm.name if entry.mm_id else '',
                'merchant_id':              entry.merchant_id,
                'merchant':                 entry.merchant.name if entry.merchant_id else '',
                'ord_rec_date':             entry.ord_rec_date,
                'order_entry_date':         entry.order_entry_date,
                'pattern_ref_no':           entry.pattern_ref_no,
                'shipment_via':             entry.shipment_via,
                'buyer_id':                 entry.buyer_id,
                'buyer':                    entry.buyer.name if entry.buyer_id else '',
                'buyer_dept_id':            entry.buyer_dept_id,
                'month':                    entry.month,
                'style_id':                 entry.style_id,
                'style':                    entry.style.name if entry.style_id else '',
                'style_type_id':            entry.style_type_id,
                'style_type':               entry.style_type.name if entry.style_type_id else '',
                'sustain_fab_id':           entry.sustain_fab_id,
                'desc':                     entry.desc,
                'revised_ex_factory_date':  entry.revised_ex_factory_date,
                'ex_factory_date':          ex_factory_date,
                'gray_fabric':              entry.gray_fabric,
                'buyer_style_id':           entry.buyer_style_id,
                'buyer_style_no':           entry.buyer_style.name if entry.buyer_style_id else '',
                'gray_fabric_type_id':      entry.gray_fabric_type_id,
                'approx_sam':               entry.approx_sam,
                'season_id':                entry.season_id,
                'fabric_type_id':           entry.fabric_type_id,
                'emplishment_id':           entry.emplishment_id,
                'no_of_stitch':             entry.no_of_stitch,                    
                'currency_id':              entry.currency_id,
                'currency':                 entry.currency.name if entry.currency_id else '',
                'order_qty':                entry.order_qty,
                'price':                    entry.price,
                'order_value':              entry.order_value,
                'po_qty':                   entry.po_qty,
                'remarks':                  entry.remarks,
                'plan_id':                  entry.plan_id,
                'completed':                entry.completed,
            })

        return api_response('false', 0, 'success', '', {'data': result, 'total': total_count}, '')
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, date):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = (
            PlSamplePcCostEntry.objects
            .filter(
                tenant_id=tenant_id,
                date=date
            )
            .order_by('id')
        )

        serializer = PlSamplePcCostEntrySerializer(
            queryset,
            many=True
        )

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            ''
        )
    
class GetCbrToDoListForResponsibleDataAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            entry = (
                CbrEntry.objects
                .select_related('mm', 'merchant', 'buyer', 'buyer_style', 'style', 'currency')
                .get(id=cbr_id, tenant_id=tenant_id)
            )
        except CbrEntry.DoesNotExist:
            return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

        ex_factory_date = (
            entry.revised_ex_factory_date
            if entry.revised_ex_factory_date and entry.revised_ex_factory_date != '0000-00-00'
            else entry.ex_factory_date
        )

        order_lead_time = (
            (ex_factory_date - entry.ord_rec_date).days
            if ex_factory_date and entry.ord_rec_date else None
        )

        cbr_data = {
            'mm_id':            entry.mm_id,
            'mm_name':          entry.mm.name if entry.mm_id else '',
            'merchant_id':      entry.merchant_id,
            'merchant':         entry.merchant.name if entry.merchant_id else '',
            'buyer_id':         entry.buyer_id,
            'buyer':            entry.buyer.name if entry.buyer_id else '',
            'buyer_style_id':   entry.buyer_style_id,
            'buyer_style_no':   entry.buyer_style.name if entry.buyer_style_id else '',
            'style_id':         entry.style_id,
            'style':            entry.style.name if entry.style_id else '',
            'currency_id':      entry.currency_id,
            'currency':         entry.currency.name if entry.currency_id else '',
            'cbr_no':           entry.cbr_no,
            'ord_rec_date':     entry.ord_rec_date,
            'ex_factory_date':  ex_factory_date,
            'order_qty':        entry.order_qty,
            'price':            entry.price,
            'order_value':      entry.order_value,
            'po_qty':           entry.po_qty,
            'cmp_id':           entry.cmp_id,
            'fin_year':         entry.ord_rec_date.year if entry.ord_rec_date else None,
            'order_lead_time':  order_lead_time,
        }

        activity_det = RawQueryService.fetch_all("""
            SELECT
                pud.issue_entry_id,
                pud.completed,
                pud.activity_behavior,
                pud.src_activity_id as src_activity_id,
                pud.activity_type,
                pud.plan_mas_id,
                pud.id                  AS qr_id,
                pud.cbr_id,
                pud.activity_id,
                pud.plan_st_date,
                pud.plan_end_date,
                ifnull(pud.act_st_date,'0000-00-00') as act_st_date,
                ifnull(pud.act_end_date,'0000-00-00') as act_end_date,          
                pud.user_id,
                pud.id,
                pud.reject_cnt,
                pud.color_id,
                pud.act_deviation,
                pud.total_deviation,
                pud.order_status        AS status,
                ta.sequence,
                am.name                 AS title,
                u.username          AS user,
                ped.sequence            AS entry_sequence,
                ped.id                  AS plan_entry_det_id
            FROM pl_plan_user_det pud
            INNER JOIN pl_plan_entry_mas pem  ON pem.id = pud.plan_mas_id
            LEFT JOIN pl_template_activity ta  ON ta.template_mas_id = pem.template_id
                                              AND ta.activity_id = pud.activity_id
            LEFT JOIN activity_mas am          ON am.id = pud.activity_id
            LEFT JOIN pl_plan_entry_det ped    ON ped.plan_mas_id = pem.id
                                              AND ped.activity_id = pud.activity_id
            LEFT JOIN users u              ON u.user_id = pud.user_id
            WHERE pud.cbr_id = %s
              AND am.type = 'pre_production'
            ORDER BY ped.id, ped.sequence ASC
        """, [cbr_id])

        for act in activity_det:
            # Append color name to title if color is set
            if act.get('color_id') and act['color_id'] != 0:
                color = RawQueryService.fetch_one(
                    "SELECT name FROM color_mas WHERE id = %s", [act['color_id']]
                )
                act['color'] = color['name'] if color else ''
                act['title'] = f"{act['title']}-{act['color']}"

            # Append reject count to title if any
            if act.get('reject_cnt') and act['reject_cnt'] > 0:
                act['title'] = f"{act['title']}-{act['reject_cnt']}"

            # Get status CSS from color_mas
            # status_css = RawQueryService.fetch_one(
            #     "SELECT css_class FROM color_mas WHERE status = %s", [act['status']]
            # )
            # act['status_css'] = status_css['css_class'] if status_css else ''
            act['status_css'] =  ''

        cbr_data['total_activity_det'] = activity_det

        return api_response('false', 0, 'success', '', cbr_data, '')
    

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
    

from apps.client_user.utils.task_helpers import (
    update_deviation_for_task,
    get_status_for_plan_activity,
    check_and_update_pre_prod_completion,
    get_single_child_parent_chain,
)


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
                update_deviation_for_task(save_ud)
                get_status_for_plan_activity(save_ud)
                check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id)

                # Save receipt entry
                PlanUserDet.objects.filter(id=issue_entry_id).update(
                    act_st_date = completed_date,
                    qty         = qty,
                )
                update_deviation_for_task(issue_entry_id)
                get_status_for_plan_activity(issue_entry_id)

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

                update_deviation_for_task(save_ud)
                get_status_for_plan_activity(save_ud)
                check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id)

        else:
            if activity_status == 'need_start':
                PlanUserDet.objects.filter(id=save_ud).update(
                    act_st_date    = completed_date,
                    issue_entry_id = issue_entry_id,
                    qty            = qty,
                )
                update_deviation_for_task(save_ud)
                get_status_for_plan_activity(save_ud)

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

                update_deviation_for_task(save_ud)
                get_status_for_plan_activity(save_ud)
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
                update_deviation_for_task(row['save_ud'])
                get_status_for_plan_activity(row['save_ud'])

        return api_response('true', 0, 'success', 'Task Rejected', '', '')