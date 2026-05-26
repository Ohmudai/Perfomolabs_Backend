from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from apps.client_user.models.planner.pl_template_mas import PlTemplateMas, PlTemplateActivity
from apps.client_user.models.Common.order_style_no import OrderStyleNoMas
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.Common.merchandiser_mas import MerchantMas
from apps.client_user.models.Common.currency import CurrencyMas
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.planner.pl_plan_mas import PlPlanResponsibilityDet,PlPlanEntryDet,PlPlanEntryMas
from apps.client_user.models.planner.pl_company_config import PlCmpConfigModel
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.models.planner.revised_plan_entry_det_log import RevisedPlanEntryDetLog
from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.serializers.planner.pl_template import PlTemplateMasSerializer, PlTemplateActivitySerializer
from apps.client_user.services.raw_query_service import RawQueryService
from apps.client_user.services.instant_task_service import get_product_config
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from django.db import transaction
import json

class PlCbrSBForPlanAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, edit=None):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        if edit:
            data = RawQueryService.fetch_all(
                "SELECT id AS value,cbr_no as name FROM cbr_entry WHERE id = %s AND tenant_id = %s",
                [edit, tenant_id]
            )
        else:
            data = RawQueryService.fetch_all(
                "SELECT id AS value, cbr_no as name FROM cbr_entry WHERE ifnull(plan_id,0) = 0 AND tenant_id = %s ORDER BY cbr_no ASC",
                [tenant_id]
            )

        return api_response('false', 0, 'success', '', data, '')

class PlCloneCbrSBForPlanAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, edit=None):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        if edit:
            data = RawQueryService.fetch_all(
                "SELECT id AS value,cbr_no as name FROM cbr_entry WHERE id = %s AND tenant_id = %s",
                [edit, tenant_id]
            )
        else:
            data = RawQueryService.fetch_all(
                "SELECT id AS value, cbr_no as name FROM cbr_entry WHERE ifnull(plan_id,0) != 0 AND tenant_id = %s ORDER BY cbr_no ASC",
                [tenant_id]
            )

        return api_response('false', 0, 'success', '', data, '')
    

class GetCbrDetAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            entry = (
                CbrEntry.objects
                .select_related('mm', 'merchant', 'buyer', 'style', 'currency', 'season', 'style_type', 'buyer_dept')
                .get(id=cbr_id, tenant_id=tenant_id)
            )
        except CbrEntry.DoesNotExist:
            return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

        ex_date = entry.revised_ex_factory_date or entry.ex_factory_date
        order_lead_time = (ex_date - entry.ord_rec_date).days if ex_date and entry.ord_rec_date else None

        data = {
            'mm_id':                    entry.mm_id,
            'mm_name':                  entry.mm.name if entry.mm_id else '',
            'merchant_id':              entry.merchant_id,
            'merchant':                 entry.merchant.name if entry.merchant_id else '',
            'buyer_id':                 entry.buyer_id,
            'buyer':                    entry.buyer.name if entry.buyer_id else '',
            'buyer_dept_id':            entry.buyer_dept_id,
            'style_id':                 entry.style_id,
            'style':                    entry.style.name if entry.style_id else '',
            'style_type_id':            entry.style_type_id,
            'currency_id':              entry.currency_id,
            'currency':                 entry.currency.name if entry.currency_id else '',
            'season_id':                entry.season_id,
            'fabric_type_id':           entry.fabric_type_id,
            'emplishment_id':           entry.emplishment_id,
            'ord_rec_date':             entry.ord_rec_date,
            'ex_factory_date':          entry.ex_factory_date,
            'revised_ex_factory_date':  entry.revised_ex_factory_date,
            'month':                    entry.month,
            'desc':                     entry.desc,
            'gray_fabric':              entry.gray_fabric,
            'approx_sam':               entry.approx_sam,
            'order_qty':                entry.order_qty,
            'price':                    entry.price,
            'order_value':              entry.order_value,
            'po_qty':                   entry.po_qty,
            'cmp_id':                   entry.cmp_id,
            'fin_year':                 entry.ord_rec_date.year if entry.ord_rec_date else None,
            'order_lead_time':          order_lead_time,
            'cbr_id':                   cbr_id,
            'weekly_holiday':           '',
        }

        readonly_activitys = RawQueryService.fetch_all(
            "SELECT id AS activity_id FROM activity_mas WHERE plan_days_edit_flg = 0 AND tenant_id = %s",
            [tenant_id]
        )
        data['readonly_activitys'] = readonly_activitys

        return api_response('false', 0, 'success', '', data, '')
    

class GetTemplateActivityAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, template_id, fin_year, cbr_id):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        product_config = get_product_config(tenant_id)

        # ── Template activities (ordered by sequence) ─────────────────
        template_activities = (
            PlTemplateActivity.objects
            .select_related('activity')
            .filter(template_mas_id=template_id)
            .order_by('sequence')
        )

        if not template_activities.exists():
            return api_response('false', 1, 'error', 'Template not found', '', '')

        # ── helper: extract raw int FK id safely ──────────────────────
        def get_resp_id(act):
            rid = act.responsible_id
            if rid is None:
                return None
            # if Django returned the object instead of int, get pk
            return rid.pk if hasattr(rid, 'pk') else int(rid)

        # ── Responsibility name cache ──────────────────────────────────
        resp_ids = set()
        for ta in template_activities:
            if ta.activity:
                rid = get_resp_id(ta.activity)
                if rid:
                    resp_ids.add(rid)

        responsibility_cache = {
            r['id']: r['name']
            for r in ResponsibilityMas.objects.filter(id__in=resp_ids).values('id', 'name')
        }

        # ── Template activity detail ───────────────────────────────────
        template_activity_det = []
        for ta in template_activities:
            act = ta.activity
            if not act:
                continue

            rid = get_resp_id(act)
            raw_type = act.type or ''
            resolved_type = 'pre_production' if raw_type == 'sourcing' else raw_type

            template_activity_det.append({
                'template_mas_id':   get_fk_id(ta, 'template_mas_id'),
                'activity_id':       get_fk_id(ta, 'activity_id'),
                'duration':          ta.duration,
                'source_delay':      ta.source_delay,
                'src_activity':      ta.src_activity_id,
                'sequence':          ta.sequence,
                'no_of_pcs':         ta.no_of_pcs,
                'name':              act.name or '',
                'type':              resolved_type,
                'activity_behavior': act.activity_behavior or '',
                'activity_type':     act.activity_type or '',
                'responsible_id':    rid or '',
                'responsible_name':  responsibility_cache.get(rid, ''),
            })

        # ── Distinct responsibilities (ordered by sequence) ───────────
        ordered_resp_ids = list(
            dict.fromkeys(
                get_resp_id(ta.activity)
                for ta in template_activities
                if ta.activity and get_resp_id(ta.activity)
            )
        )

        responsibility_det = []
        for responsible_id in ordered_resp_ids:

            res_users = list(
                PlUserConfigModel.objects
                .select_related('user')
                .extra(
                    where=["FIND_IN_SET(%s, pl_user_config.res_ids)"],
                    params=[responsible_id]
                )
                .filter(user__status_id=1, tenant_id=tenant_id)
                .order_by('user__first_name')
                .values('user__user_id', 'user__first_name', 'user__last_name')
            )

            res_users_formatted = [
                {'value': u['user__user_id'], 'name': f"{u['user__first_name']} {u['user__last_name']}".strip()}
                for u in res_users
            ]

            entry = {
                'responsible_id':     responsible_id,
                'responsiblity_name': responsibility_cache.get(responsible_id, ''),
                'res_users':          res_users_formatted,
            }

            if len(res_users_formatted) == 1:
                entry['user_id'] = res_users_formatted[0]['value']

            responsibility_det.append(entry)

        # ── Holidays ──────────────────────────────────────────────────
        holidays = []

        # ── All active activities ─────────────────────────────────────
        all_activities_qs = (
            ActivityMas.objects
            .filter(status=1)
            .order_by('name')
        )

        all_resp_ids = set()
        for act in all_activities_qs:
            rid = get_resp_id(act)
            if rid:
                all_resp_ids.add(rid)
        all_resp_ids.update(resp_ids)

        full_responsibility_cache = {
            r['id']: r['name']
            for r in ResponsibilityMas.objects
            .filter(id__in=all_resp_ids)
            .values('id', 'name')
        }

        all_activity = []
        for act in all_activities_qs:
            rid = get_resp_id(act)
            raw_type = act.type or ''
            resolved_type = 'pre_production' if raw_type == 'sourcing' else raw_type

            all_activity.append({
                'activity_id':       act.id if not hasattr(act.id, 'pk') else act.id.pk,
                'name':              act.name or '',
                'responsible_id':    rid or '',
                'responsible_name':  full_responsibility_cache.get(rid, ''),
                'type':              resolved_type,
                'activity_behavior': act.activity_behavior or '',
                'activity_type':     act.activity_type or '',
                'duration':          0,
                'selected':          0,
            })

        data = {
            'template_activity_det': template_activity_det,
            'responsibility_det':    responsibility_det,
            'holidays':              holidays,
            'all_activity':          all_activity,
            'product_config':          product_config,
        }

        return api_response('false', 0, 'success', '', data, '')
    
def get_resp_id(act):
    rid = act.responsible_id
    if rid is None:
        return None
    return rid.pk if hasattr(rid, 'pk') else int(rid)

def get_fk_id(obj, field):
    val = getattr(obj, field)
    if val is None:
        return None
    return val.pk if hasattr(val, 'pk') else val


from datetime import date, timedelta
from django.db import connection


def update_eligible_user(plan_mas_id, tenant_id):
    tasks = list(PlanUserDet.objects.filter(plan_mas_id=plan_mas_id))

    if not tasks:
        return {'status': False, 'activity_id': None}

    # ── fetch config once ─────────────────────────────────────
    config = (
        PlCmpConfigModel.objects
        .filter(tenant_id=tenant_id)
        .values('outward_person_id')
        .first()
    )
    courier_user         = config['outward_person_id'] if config else None   
    file_hand_over_person = None   # map to your config field if exists
    grey_booking_person   = None   # map to your config field if exists

    last_activity_id = None

    for t in tasks:
        eligible_user = None
        last_activity_id = t.activity_id

        if t.activity_behavior == 'normal':
            eligible_user = courier_user

        elif t.activity_behavior == 'internal_issue':
            rec_user = (
                PlanUserDet.objects
                .filter(
                    plan_mas_id=t.plan_mas_id,
                    src_activity_id=t.activity_id,
                    color_id=t.color_id,
                    activity_behavior='internal_receipt'
                )
                .values('user_id')
                .first()
            )
            if rec_user:
                eligible_user = rec_user['user_id']
            else:
                if str(t.activity_id) == '15':
                    eligible_user = file_hand_over_person
                elif str(t.activity_id) == '10055':
                    eligible_user = grey_booking_person
                else:
                    eligible_user = t.user_id

        else:
            issue_user = (
                PlanUserDet.objects
                .filter(
                    plan_mas_id=t.plan_mas_id,
                    activity_id=t.src_activity_id,
                    color_id=t.color_id,
                )
                .values('user_id')
                .first()
            )
            eligible_user = issue_user['user_id'] if issue_user else None

        if not eligible_user:
            return {'status': False, 'activity_id': t.activity_id}

        PlanUserDet.objects.filter(id=t.id).update(eligible_user_id=eligible_user)

    return {'status': True, 'activity_id': last_activity_id}


def update_activity_deviation(plan_mas_id):
    # fetch pre_production activity ids once
    pre_prod_ids = list(
        ActivityMas.objects
        .filter(type='pre_production')
        .values_list('id', flat=True)
    )

    plan_dets = list(
        PlanUserDet.objects
        .filter(
            plan_mas_id=plan_mas_id,
            activity_id__in=pre_prod_ids
        )
        .exclude(activity_id=26)
        .order_by('id')
        .values(
            'id', 'plan_mas_id', 'activity_id', 'src_activity_id',
            'color_id', 'completed', 'act_st_date', 'act_end_date',
            'plan_st_date', 'plan_end_date', 'total_deviation'
        )
    )

    today = date.today()

    for det in plan_dets:
        det_id      = det['id']
        src_act_id  = det['src_activity_id']
        completed   = det['completed']
        act_st_date = det['act_st_date']
        act_end_date= det['act_end_date']
        plan_st_date= det['plan_st_date']
        plan_end_date=det['plan_end_date']

        # check if src_activity is sourcing type
        src_is_sourcing = False
        if src_act_id:
            src_type = (
                ActivityMas.objects
                .filter(id=src_act_id)
                .values_list('type', flat=True)
                .first()
            )
            src_is_sourcing = (src_type == 'sourcing')

        act_deviation   = 0
        total_deviation = 0
        order_deviation = 0

        not_started = (not act_st_date) or (str(act_st_date) == '0000-00-00')

        if src_act_id == 26 or src_is_sourcing:
            # ── sourcing / order-sheet source ────────────────────
            if completed == 0 and not_started:
                ref_date    = act_st_date or today
                deviation   = (ref_date - plan_st_date).days if act_st_date else (today - plan_st_date).days
                deviation   = max(deviation, 0)
                act_deviation = total_deviation = order_deviation = deviation
            else:
                ref_date    = act_end_date or today
                deviation   = (ref_date - plan_end_date).days if act_end_date else (today - plan_end_date).days
                act_deviation = total_deviation = order_deviation = deviation

        else:
            # ── normal source ────────────────────────────────────
            # check color-wise count for src_activity
            src_count = PlanUserDet.objects.filter(
                plan_mas_id=plan_mas_id,
                activity_id=src_act_id
            ).count()

            if completed == 0 and not_started:
                # get src total_deviation
                if src_count > 1:
                    src_row = (
                        PlanUserDet.objects
                        .filter(
                            plan_mas_id=plan_mas_id,
                            activity_id=src_act_id,
                            color_id=det['color_id']
                        )
                        .values('total_deviation', 'completed')
                        .first()
                    )
                else:
                    src_row = (
                        PlanUserDet.objects
                        .filter(
                            plan_mas_id=plan_mas_id,
                            activity_id=src_act_id
                        )
                        .values('total_deviation', 'completed')
                        .first()
                    )

                src_delay     = src_row['total_deviation'] if src_row else 0
                src_completed = src_row['completed']       if src_row else 0
                src_delay     = src_delay or 0

                adjusted_plan_st = plan_st_date + timedelta(days=src_delay)
                ref_date         = act_st_date or today
                start_deviation  = (ref_date - adjusted_plan_st).days

                act_deviation   = start_deviation if src_completed != 0 else 0
                total_deviation = (src_delay + start_deviation) if src_completed != 0 else 0

                # order deviation (raw, no src adjustment)
                raw_dev       = (ref_date - plan_st_date).days
                order_deviation = max(raw_dev, 0)

            else:
                # completed or started
                if src_count > 1:
                    src_row = (
                        PlanUserDet.objects
                        .filter(
                            plan_mas_id=plan_mas_id,
                            activity_id=src_act_id,
                            color_id=det['color_id']
                        )
                        .values('total_deviation')
                        .first()
                    )
                else:
                    src_row = (
                        PlanUserDet.objects
                        .filter(
                            plan_mas_id=plan_mas_id,
                            activity_id=src_act_id
                        )
                        .values('total_deviation')
                        .first()
                    )

                src_delay        = src_row['total_deviation'] if src_row else 0
                src_delay        = src_delay or 0
                adjusted_plan_end = plan_end_date + timedelta(days=src_delay)
                ref_date          = act_end_date or today
                end_deviation     = (ref_date - adjusted_plan_end).days

                act_deviation   = end_deviation
                total_deviation = src_delay + end_deviation

                # order deviation
                raw_end_dev   = (ref_date - plan_end_date).days
                order_deviation = raw_end_dev

        PlanUserDet.objects.filter(id=det_id).update(
            act_deviation=act_deviation,
            total_deviation=total_deviation,
            order_deviation=order_deviation,
        )


def update_status_for_task(plan_mas_id):
    pre_prod_ids = list(
        ActivityMas.objects
        .filter(type='pre_production')
        .values_list('id', flat=True)
    )

    plan_dets = list(
        PlanUserDet.objects
        .filter(plan_mas_id=plan_mas_id, activity_id__in=pre_prod_ids)
        .values('id', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date')
    )

    today = date.today()

    for det in plan_dets:
        act_st_date  = det['act_st_date']
        act_end_date = det['act_end_date']
        plan_st_date = det['plan_st_date']
        plan_end_date= det['plan_end_date']

        has_act_st  = act_st_date  and str(act_st_date)  != '0000-00-00'
        has_act_end = act_end_date and str(act_end_date) != '0000-00-00'

        if has_act_st:
            if has_act_end:
                # completed — check if on time
                if today <= plan_end_date + timedelta(days=3):
                    status = 'OnTime Completed'
                else:
                    status = 'Delay Completed'
            else:
                # started but not finished
                if today < plan_end_date:
                    status = 'Upcoming'
                elif today <= plan_end_date + timedelta(days=3):
                    status = 'Today'
                else:
                    status = 'Delay'
        else:
            # not started yet
            if today < plan_st_date:
                status = 'Upcoming'
            elif today <= plan_st_date + timedelta(days=3):
                status = 'Today'
            else:
                status = 'Delay'

        PlanUserDet.objects.filter(id=det['id']).update(order_status=status)

class AddPlanningAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        raw = request.data.get('value') or request.body
        if isinstance(raw, (str, bytes)):
            postdata = json.loads(raw)
        else:
            postdata = raw

        # postdata = request.data
        save_id  = postdata.get('id') or None

        now      = timezone.now()
        username = request.user.username if request.user.is_authenticated else ''

        def ts_fields():
            return {
                'created_time': now,
                'updated_time': now,
                'created_by':   username,
                'updated_by':   username,
                'tenant_id':    tenant_id,
            }

        try:
            with transaction.atomic():

                # ── 1. Save / update PlPlanEntryMas ──────────────────
                mas_data = {
                    'cbr_id':                  postdata['cbr_id'],
                    'template_id':             postdata['template_id'],
                    'ratio':                   postdata.get('ratio', 0),
                    'pre_production_duration': postdata.get('pre_production_duration'),
                    'production_duration':     postdata.get('production_duration'),
                    'total_duration':          postdata.get('total_duration'),
                    'plan_st_date':            postdata.get('plan_st_date'),
                    'plan_end_date':           postdata.get('plan_end_date'),
                    **ts_fields(),
                }

                if save_id:
                    PlPlanEntryMas.objects.filter(
                        id=save_id,
                        tenant_id=tenant_id
                    ).update(**mas_data)
                    plan_mas_id = int(save_id)

                    # delete user dets for re-creation
                    PlanUserDet.objects.filter(
                        plan_mas_id=plan_mas_id,
                        tenant_id=tenant_id
                    ).delete()

                    # delete removed entry dets
                    removed_ids = postdata.get('removedIds', [])
                    if removed_ids:
                        PlPlanEntryDet.objects.filter(
                            id__in=removed_ids,
                            tenant_id=tenant_id
                        ).delete()

                    # delete removed responsibility dets
                    removed_resp_ids = postdata.get('removedResponsibleIds', [])
                    if removed_resp_ids:
                        PlPlanResponsibilityDet.objects.filter(
                            id__in=removed_resp_ids,
                            tenant_id=tenant_id
                        ).delete()
                else:
                    plan_mas = PlPlanEntryMas.objects.create(**mas_data)
                    plan_mas_id = plan_mas.id

                # ── 2. Save plan entry details ────────────────────────
                for item in postdata.get('template_activity_det', []):
                    item_id = item.get('id') or None
                    det_data = {
                        'plan_mas_id':       plan_mas_id,
                        'activity_id':       item['activity_id'],
                        'sequence':          item.get('sequence'),
                        'src_activity_id':   item.get('src_activity'),
                        'source_delay':      item.get('source_delay'),
                        'duration':          item.get('duration'),
                        'activity_st_date':  item['activity_st_date'],
                        'activity_end_date': item['activity_end_date'],
                        **ts_fields(),
                    }
                    if item_id:
                        PlPlanEntryDet.objects.filter(
                            id=item_id,
                            tenant_id=tenant_id
                        ).update(**det_data)
                    else:
                        PlPlanEntryDet.objects.create(**det_data)

                # ── 3. CBR info ───────────────────────────────────────
                cbr = (
                    CbrEntry.objects
                    .only('cmp_id', 'created_time')
                    .get(id=postdata['cbr_id'], tenant_id=tenant_id)
                )
                cmp_id         = cbr.cmp_id or 0
                act_entry_date = cbr.created_time.date() if cbr.created_time else None

                # ── 4. first_activity for this company ────────────────
                if cmp_id and cmp_id != 0:
                    config = (
                        PlCmpConfigModel.objects
                        .filter(cmp_id=cmp_id, tenant_id=tenant_id)
                        .values('first_activity_id')
                        .first()
                    )
                else:
                    config = (
                        PlCmpConfigModel.objects
                        .filter(tenant_id=tenant_id)
                        .values('first_activity_id')
                        .first()
                    )
                first_activity_id = config['first_activity_id'] if config else None
          

                # ── 5. color-wise PO details for CBR ─────────────────
                # color_wise = list(
                #     RawQueryService.fetch_all(
                #         "SELECT color_id FROM cbr_po_clrwise WHERE cbr_id = %s",
                #         [postdata['cbr_id']]
                #     )
                # )

                color_wise = []

                # ── 6. Save responsibility dets + plan user dets ──────
                template_activity_det = postdata.get('template_activity_det', [])

                for res in postdata.get('responsibility_det', []):
                    res_id   = res.get('id') or None
                    resp_data = {
                        'plan_mas_id':    plan_mas_id,
                        'responsible_id': res['responsible_id'],
                        'user_id':        res['user_id'],
                        **ts_fields(),
                    }
                    if res_id:
                        PlPlanResponsibilityDet.objects.filter(
                            id=res_id,
                            tenant_id=tenant_id
                        ).update(**resp_data)
                    else:
                        PlPlanResponsibilityDet.objects.create(**resp_data)

                    for act in template_activity_det:
                        if str(res['responsible_id']) != str(act.get('responsible_id')):
                            continue

                        # clr_wise_activity flag
                        activity_row = (
                            ActivityMas.objects
                            .filter(id=act['activity_id'])
                            .values('clr_wise_activity')
                            .first()
                        )
                        clr_wise_activity = (
                            activity_row['clr_wise_activity']
                            if activity_row else False
                        )

                        # act_st_date / act_end_date / completed
                        act_st_date  = None
                        act_end_date = None
                        completed    = None

                        if (
                            first_activity_id and
                            str(first_activity_id) == str(act['activity_id'])
                        ):
                            act_st_date  = act_entry_date
                            act_end_date = act_entry_date
                            completed    = 1

                        base_user_det = {
                            'plan_mas_id':       plan_mas_id,
                            'cbr_id':            postdata['cbr_id'],
                            'user_id':           res['user_id'],
                            'eligible_user_id':  res['user_id'],
                            'activity_id':       act['activity_id'],
                            'src_activity_id':   act.get('src_activity'),
                            'activity_behavior': act.get('activity_behavior', ''),
                            'activity_type':     act.get('activity_type', ''),
                            'plan_st_date':      act['activity_st_date'],
                            'plan_end_date':     act['activity_end_date'],
                            'act_st_date':       act_st_date,
                            'act_end_date':      act_end_date,
                            'completed':         completed,
                            **ts_fields(),
                        }

                        if color_wise and clr_wise_activity:
                            for clr in color_wise:
                                PlanUserDet.objects.create(
                                    **base_user_det,
                                    color_id=clr['color_id'],
                                )
                        else:
                            PlanUserDet.objects.create(**base_user_det)

                # ── 7. Link plan to CBR ───────────────────────────────
                CbrEntry.objects.filter(
                    id=postdata['cbr_id'],
                    tenant_id=tenant_id
                ).update(plan_id=plan_mas_id)

                # ── 8. Validation ─────────────────────────────────────
                validation = update_eligible_user(plan_mas_id, tenant_id)

                if not validation['status']:
                    failed_activity_id = validation.get('activity_id')
                    act_name = (
                        ActivityMas.objects
                        .filter(id=failed_activity_id)
                        .values_list('name', flat=True)
                        .first() or 'Unknown'
                    )
                    raise ValidationError(
                        f'Validation Failed for {act_name}|{failed_activity_id}'
                    )

                update_activity_deviation(plan_mas_id)
                update_status_for_task(plan_mas_id)

        except ValidationError as e:
            parts = str(e.message).split('|')
            return api_response(
                'true', 1, 'warn',
                parts[0],
                {'failed_activity_id': parts[1] if len(parts) > 1 else None},
                ''
            )
        except CbrEntry.DoesNotExist:
            return api_response('false', 1, 'error', 'CBR not found', '', '')
        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')

        if save_id:
            return api_response('true', 0, 'success', 'Plan Updated', validation, '')
        else:
            return api_response('true', 0, 'success', 'Plan Saved', postdata, '')
        

import json
from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


# ── helpers ───────────────────────────────────────────────────────────────────

RATIO_MAP = {'0': '70:30', '1': '65:35', '2': '60:40'}

def get_resp_id(act):
    rid = act.responsible_id
    if rid is None:
        return None
    return rid.pk if hasattr(rid, 'pk') else rid

def resolve_type(raw_type):
    raw = raw_type or ''
    return 'pre_production' if raw == 'sourcing' else raw

def build_responsibility_det(plan_id, tenant_id):
    resp_list = list(
        PlPlanResponsibilityDet.objects
        .filter(plan_mas_id=plan_id, tenant_id=tenant_id)
        .values('id', 'responsible_id', 'user_id')
    )

    resp_ids = [r['responsible_id'] for r in resp_list]
    user_ids = [r['user_id'] for r in resp_list]

    resp_cache = {
        r['id']: r['name']
        for r in ResponsibilityMas.objects.filter(id__in=resp_ids).values('id', 'name')
    }
    user_cache = {
        u['user__user_id']: f"{u['user__first_name']} {u['user__last_name']}".strip()
        for u in PlUserConfigModel.objects
            .filter(user__user_id__in=user_ids)
            .select_related('user')
            .values('user__user_id', 'user__first_name', 'user__last_name')
    }

    result = []
    for r in resp_list:
        responsible_id = r['responsible_id']

        res_users = list(
            PlUserConfigModel.objects
            .select_related('user')
            .extra(
                where=["FIND_IN_SET(%s, pl_user_config.res_ids)"],
                params=[responsible_id]
            )
            .filter(user__status_id=1, tenant_id=tenant_id)
            .order_by('user__first_name')
            .values('user__user_id', 'user__first_name', 'user__last_name')
        )

        res_users_formatted = [
            {
                'value': u['user__user_id'],
                'name':  f"{u['user__first_name']} {u['user__last_name']}".strip()
            }
            for u in res_users
        ]

        result.append({
            'id':               r['id'],
            'responsible_id':   responsible_id,
            'responsiblity_name': resp_cache.get(responsible_id, ''),
            'user_id':          r['user_id'],
            'assigned_user':    user_cache.get(r['user_id'], ''),
            'res_users':        res_users_formatted,
        })

    return result


def build_all_activity(resp_cache=None):
    all_acts = list(
        ActivityMas.objects
        .filter(status=1)
        .order_by('name')
    )

    all_resp_ids = set(get_resp_id(a) for a in all_acts if get_resp_id(a))
    cache = resp_cache or {
        r['id']: r['name']
        for r in ResponsibilityMas.objects.filter(id__in=all_resp_ids).values('id', 'name')
    }

    result = []
    for act in all_acts:
        rid = get_resp_id(act)
        result.append({
            'activity_id':       act.id,
            'name':              act.name or '',
            'responsible_id':    rid or '',
            'responsible_name':  cache.get(rid, ''),
            'type':              resolve_type(act.type),
            'activity_behavior': act.activity_behavior or '',
            'activity_type':     act.activity_type or '',
            'duration':          0,
            'selected':          0,
        })
    return result


# ── 1. GetPlanningAPI ─────────────────────────────────────────────────────────

class GetPlanningAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, plan_id):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            plan = (
                PlPlanEntryMas.objects
                .select_related('cbr', 'template')
                .get(id=plan_id, tenant_id=tenant_id)
            )
        except PlPlanEntryMas.DoesNotExist:
            return api_response('false', 1, 'error', 'Plan not found', '', '')

        cbr = plan.cbr

        # style name
        style = (
            OrderStyleNoMas.objects
            .filter(id=cbr.style_id)
            .values_list('name', flat=True)
            .first() or ''
        )

        # cbr related names
        mm = MarketingManagerMas.objects.filter(id=cbr.mm_id).values('name').first()
        buyer = BuyerMas.objects.filter(id=cbr.buyer_id).values('name').first()
        merchant = MerchantMas.objects.filter(id=cbr.merchant_id).values('name').first()
        currency = CurrencyMas.objects.filter(id=cbr.currency_id).values('name').first()

        # order lead time
        ex_date = cbr.revised_ex_factory_date or cbr.ex_factory_date
        order_lead_time = (ex_date - cbr.ord_rec_date).days if ex_date and cbr.ord_rec_date else 0

        # template activity det
        entry_dets = list(
            PlPlanEntryDet.objects
            .filter(plan_mas_id=plan_id, tenant_id=tenant_id)
            .order_by('sequence', 'id')
        )

        act_ids     = [d.activity_id for d in entry_dets]
        src_act_ids = [d.src_activity_id for d in entry_dets if d.src_activity_id]

        act_cache = {
            a['id']: a
            for a in ActivityMas.objects
                .filter(id__in=act_ids)
                .values('id', 'name', 'responsible_id', 'type', 'activity_type', 'activity_behavior')
        }
        src_act_cache = {
            a['id']: a['name']
            for a in ActivityMas.objects
                .filter(id__in=src_act_ids)
                .values('id', 'name')
        }

        resp_ids = set(a['responsible_id'] for a in act_cache.values() if a['responsible_id'])
        resp_cache = {
            r['id']: r['name']
            for r in ResponsibilityMas.objects.filter(id__in=resp_ids).values('id', 'name')
        }

        template_activity_det = []
        for d in entry_dets:
            act = act_cache.get(d.activity_id, {})
            rid = act.get('responsible_id')

            # plan_user_det_id
            pud = (
                PlanUserDet.objects
                .filter(plan_mas_id=plan_id, activity_id=d.activity_id)
                .values('id')
                .first()
            )
            plan_user_det_id = pud['id'] if pud else None

            # edit_flg
            started_cnt = PlanUserDet.objects.filter(
                plan_mas_id=plan_id,
                activity_id=d.activity_id,
            ).exclude(act_st_date=None).count()
            edit_flg = started_cnt == 0

            # src_name
            src_act_id = d.src_activity_id
            if str(src_act_id) == '-1':
                src_name = 'Order Sheet'
            else:
                src_name = src_act_cache.get(src_act_id, '')

            # assigned_user
            resp_det = (
                PlPlanResponsibilityDet.objects
                .filter(plan_mas_id=plan_id, responsible_id=rid)
                .select_related('user')
                .first()
            )
            assigned_user = ''
            if resp_det and resp_det.user:
                u = resp_det.user
                assigned_user = f"{u.first_name} {u.last_name}".strip()

            template_activity_det.append({
                'id':                d.id,
                'plan_mas_id':       d.plan_mas_id,
                'activity_id':       d.activity_id,
                'sequence':          d.sequence,
                'src_activity':      src_act_id,
                'src_name':          src_name,
                'source_delay':      d.source_delay,
                'duration':          d.duration,
                'activity_st_date':  d.activity_st_date,
                'activity_end_date': d.activity_end_date,
                'name':              act.get('name') or '',
                'type':              resolve_type(act.get('type')),
                'activity_type':     act.get('activity_type') or '',
                'activity_behavior': act.get('activity_behavior') or '',
                'responsible_id':    rid or '',
                'responsible_name':  resp_cache.get(rid, ''),
                'plan_user_det_id':  plan_user_det_id,
                'edit_flg':          edit_flg,
                'assigned_user':     assigned_user,
            })

        responsibility_det = build_responsibility_det(plan_id, tenant_id)

        data = {
            'id':                      plan.id,
            'cbr_id':                  plan.cbr_id,
            'template_id':             plan.template_id,
            'template_name':           plan.template.name if plan.template else '',
            'total_duration':          plan.total_duration,
            'plan_st_date':            plan.plan_st_date,
            'plan_end_date':           plan.plan_end_date,
            'pre_production_duration': plan.pre_production_duration,
            'production_duration':     plan.production_duration,
            'ratio':                   plan.ratio,
            'show_ratio':              RATIO_MAP.get(str(plan.ratio), '60:40'),
            'cbr_no':                  f"{style} / {cbr.cbr_no}",
            'style':                   style,
            'mm_name':                 mm['name'] if mm else '',
            'buyer':                   buyer['name'] if buyer else '',
            'merchant':                merchant['name'] if merchant else '',
            'currency':                currency['name'] if currency else '',
            'ord_rec_date':            cbr.ord_rec_date,
            'ex_factory_date':         cbr.ex_factory_date,
            'revised_ex_factory_date': cbr.revised_ex_factory_date,
            'order_lead_time':         order_lead_time,
            'order_qty':               cbr.order_qty,
            'price':                   cbr.price,
            'template_activity_det':   template_activity_det,
            'responsibility_det':      responsibility_det,
            'all_activity':            build_all_activity(resp_cache),
            'holidays':                [],
            'weekly_holiday':          '',
            'readonly_activitys':      list(
                ActivityMas.objects
                .filter(plan_days_edit_flg=0, tenant_id=tenant_id)
                .values('id')
            ),
            'removedIds':              [],
            'removeplanuserdetids':    [],
            'removedResponsibleIds':   [],
        }

        return api_response('false', 0, 'success', '', data, '')


# ── 2. GetClonePlanningDetAPI ─────────────────────────────────────────────────

class GetClonePlanningDetAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id, current_cbr_id=None):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        plan = (
            PlPlanEntryMas.objects
            .filter(cbr_id=cbr_id, tenant_id=tenant_id)
            .select_related('template')
            .first()
        )
        if not plan:
            return api_response('false', 1, 'error', 'Plan not found for CBR', '', '')

        plan_id = plan.id

        entry_dets = list(
            PlPlanEntryDet.objects
            .filter(plan_mas_id=plan_id, tenant_id=tenant_id)
            .values('activity_id', 'src_activity_id', 'source_delay', 'duration')
        )

        act_ids     = [d['activity_id'] for d in entry_dets]
        src_act_ids = [d['src_activity_id'] for d in entry_dets if d['src_activity_id']]

        act_cache = {
            a['id']: a
            for a in ActivityMas.objects
                .filter(id__in=act_ids)
                .values('id', 'name', 'responsible_id', 'type', 'activity_type', 'activity_behavior')
        }
        src_act_cache = {
            a['id']: a['name']
            for a in ActivityMas.objects
                .filter(id__in=src_act_ids)
                .values('id', 'name')
        }

        resp_ids = set(a['responsible_id'] for a in act_cache.values() if a['responsible_id'])
        resp_cache = {
            r['id']: r['name']
            for r in ResponsibilityMas.objects.filter(id__in=resp_ids).values('id', 'name')
        }

        template_activity_det = []
        for d in entry_dets:
            act = act_cache.get(d['activity_id'], {})
            rid = act.get('responsible_id')
            src_id = d['src_activity_id']
            src_name = 'Order Sheet' if str(src_id) == '-1' else src_act_cache.get(src_id, '')

            template_activity_det.append({
                'activity_id':       d['activity_id'],
                'src_activity':      src_id,
                'src_name':          src_name,
                'source_delay':      d['source_delay'],
                'duration':          d['duration'],
                'name':              act.get('name') or '',
                'type':              resolve_type(act.get('type')),
                'activity_type':     act.get('activity_type') or '',
                'activity_behavior': act.get('activity_behavior') or '',
                'responsible_id':    rid or '',
                'responsible_name':  resp_cache.get(rid, ''),
            })

        # responsibility det with users
        live_cbr_id = current_cbr_id if current_cbr_id and current_cbr_id != 'null' else cbr_id

        resp_list = list(
            PlPlanResponsibilityDet.objects
            .filter(plan_mas_id=plan_id, tenant_id=tenant_id)
            .values('responsible_id')
            .distinct()
        )

        responsibility_det = []
        for r in resp_list:
            responsible_id = r['responsible_id']

            res_users = list(
                PlUserConfigModel.objects
                .select_related('user')
                .extra(
                    where=["FIND_IN_SET(%s, pl_user_config.res_ids)"],
                    params=[responsible_id]
                )
                .filter(user__status_id=1, tenant_id=tenant_id)
                .order_by('user__first_name')
                .values('user__user_id', 'user__first_name', 'user__last_name')
            )

            res_users_formatted = [
                {
                    'value': u['user__user_id'],
                    'name':  f"{u['user__first_name']} {u['user__last_name']}".strip()
                }
                for u in res_users
            ]

            entry = {
                'responsible_id':     responsible_id,
                'responsiblity_name': resp_cache.get(responsible_id, ''),
                'res_users':          res_users_formatted,
            }

            if len(res_users_formatted) == 1:
                entry['user_id'] = res_users_formatted[0]['value']

            responsibility_det.append(entry)

        data = {
            'template_id':           plan.template_id,
            'template_name':         plan.template.name if plan.template else '',
            'template_activity_det': template_activity_det,
            'responsibility_det':    responsibility_det,
            'all_activity':          build_all_activity(resp_cache),
            'holidays':              [],
        }

        return api_response('false', 0, 'success', '', data, '')


# ── 3. DeletePlanningAPI ──────────────────────────────────────────────────────

class DeletePlanningAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, plan_id):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            plan = PlPlanEntryMas.objects.get(id=plan_id, tenant_id=tenant_id)
        except PlPlanEntryMas.DoesNotExist:
            return api_response('false', 1, 'error', 'Plan not found', '', '')

        with transaction.atomic():
            PlanUserDet.objects.filter(plan_mas_id=plan_id).delete()
            PlPlanResponsibilityDet.objects.filter(plan_mas_id=plan_id).delete()
            PlPlanEntryDet.objects.filter(plan_mas_id=plan_id).delete()
            plan.delete()
            CbrEntry.objects.filter(id=plan.cbr_id, tenant_id=tenant_id).update(plan_id=0)

        return api_response('true', 0, 'success', 'Plan Deleted Successfully', {
            'id':          plan_id,
            'cbr_id':      plan.cbr_id,
            'template_id': plan.template_id,
        }, '')


# ── 4. UpdateManualPlanningDatesAPI ───────────────────────────────────────────

class UpdateManualPlanningDatesAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        raw = request.data.get('value') or request.body
        if isinstance(raw, (str, bytes)):
            postdata = json.loads(raw)
        else:
            postdata = raw

        plan_mas_id = postdata.get('id')
        if not plan_mas_id:
            return api_response('false', 1, 'error', 'Plan ID required', '', '')

        now      = timezone.now()
        username = request.user.username if request.user.is_authenticated else ''

        def ts_fields():
            return {
                'created_time': now,
                'updated_time': now,
                'created_by':   username,
                'updated_by':   username,
                'tenant_id':    tenant_id,
            }

        try:
            with transaction.atomic():

                # ── log existing entry dets ───────────────────────────
                existing_dets = list(
                    PlPlanEntryDet.objects
                    .filter(plan_mas_id=plan_mas_id, tenant_id=tenant_id)
                    .values(
                        'plan_mas_id', 'activity_id', 'sequence',
                        'src_activity_id', 'source_delay', 'duration',
                        'activity_st_date', 'activity_end_date'
                    )
                )
                for d in existing_dets:
                    RevisedPlanEntryDetLog.objects.create(
                        plan_mas_id=d['plan_mas_id'],
                        activity_id=d['activity_id'],
                        sequence=d['sequence'] or 0,
                        src_activity_id=d['src_activity_id'],
                        source_delay=d['source_delay'] or 0,
                        duration=d['duration'] or 0,
                        activity_st_date=d['activity_st_date'],
                        activity_end_date=d['activity_end_date'],
                        session_id='',
                        **ts_fields(),
                    )

                # ── delete removed ids ────────────────────────────────
                removed_ids = postdata.get('removedIds', [])
                if removed_ids:
                    PlPlanEntryDet.objects.filter(
                        id__in=removed_ids, tenant_id=tenant_id
                    ).delete()

                removed_pud_ids = postdata.get('removeplanuserdetids', [])
                if removed_pud_ids:
                    PlanUserDet.objects.filter(
                        id__in=removed_pud_ids, tenant_id=tenant_id
                    ).delete()

                removed_resp_ids = postdata.get('removedResponsibleIds', [])
                if removed_resp_ids:
                    PlPlanResponsibilityDet.objects.filter(
                        id__in=removed_resp_ids, tenant_id=tenant_id
                    ).delete()

                # ── CBR info (fetched once) ───────────────────────────
                cbr = (
                    CbrEntry.objects
                    .only('cmp_id', 'created_time')
                    .get(id=postdata['cbr_id'], tenant_id=tenant_id)
                )
                act_entry_date    = cbr.created_time.date() if cbr.created_time else None

                if cbr.cmp_id and cbr.cmp_id != 0:
                    config = (
                        PlCmpConfigModel.objects
                        .filter(cmp_id=cbr.cmp_id, tenant_id=tenant_id)
                        .values('first_activity_id')
                        .first()
                    )
                else:
                    config = (
                        PlCmpConfigModel.objects
                        .filter(tenant_id=tenant_id)
                        .values('first_activity_id')
                        .first()
                    )
                first_activity_id = config['first_activity_id'] if config else None              

                # ── update / create entry dets ────────────────────────
                for item in postdata.get('template_activity_det', []):
                    item_id      = item.get('id') or None
                    pud_id       = item.get('plan_user_det_id') or None
                    edit_flg     = item.get('edit_flg')

                    det_data = {
                        'plan_mas_id':       plan_mas_id,
                        'activity_id':       item['activity_id'],
                        'sequence':          item.get('sequence'),
                        'src_activity_id':   item.get('src_activity'),
                        'source_delay':      item.get('source_delay'),
                        'duration':          item.get('duration'),
                        'activity_st_date':  item['activity_st_date'],
                        'activity_end_date': item['activity_end_date'],
                        **ts_fields(),
                    }

                    if edit_flg == 'true':
                        # update existing entry det + plan user det
                        if item_id:
                            PlPlanEntryDet.objects.filter(
                                id=item_id, tenant_id=tenant_id
                            ).update(**det_data)
                        else:
                            PlPlanEntryDet.objects.create(**det_data)

                        pud_data = {
                            'plan_mas_id':  plan_mas_id,
                            'plan_st_date': item['activity_st_date'],
                            'plan_end_date':item['activity_end_date'],
                            **ts_fields(),
                        }
                        if pud_id:
                            PlanUserDet.objects.filter(
                                id=pud_id, tenant_id=tenant_id
                            ).update(**pud_data)
                        else:
                            PlanUserDet.objects.create(**pud_data)

                    elif edit_flg == 'new':
                        # create entry det + responsibility + user det
                        if item_id:
                            PlPlanEntryDet.objects.filter(
                                id=item_id, tenant_id=tenant_id
                            ).update(**det_data)
                        else:
                            PlPlanEntryDet.objects.create(**det_data)

                        for res in postdata.get('responsibility_det', []):
                            if str(res['responsible_id']) != str(item.get('responsible_id')):
                                continue

                            res_id = res.get('id') or None
                            resp_data = {
                                'plan_mas_id':    plan_mas_id,
                                'responsible_id': res['responsible_id'],
                                'user_id':        res['user_id'],
                                **ts_fields(),
                            }
                            if res_id:
                                PlPlanResponsibilityDet.objects.filter(
                                    id=res_id, tenant_id=tenant_id
                                ).update(**resp_data)
                            else:
                                PlPlanResponsibilityDet.objects.create(**resp_data)

                            act_st_date  = None
                            act_end_date = None
                            completed    = None

                            if (
                                first_activity_id and
                                str(first_activity_id) == str(item['activity_id'])
                            ):
                                act_st_date  = act_entry_date
                                act_end_date = act_entry_date
                                completed    = 1

                            PlanUserDet.objects.create(
                                plan_mas_id=plan_mas_id,
                                cbr_id=postdata['cbr_id'],
                                user_id=res['user_id'],
                                eligible_user_id=res['user_id'],
                                activity_id=item['activity_id'],
                                src_activity_id=item.get('src_activity'),
                                activity_behavior=item.get('activity_behavior', ''),
                                activity_type=item.get('activity_type', ''),
                                plan_st_date=item['activity_st_date'],
                                plan_end_date=item['activity_end_date'],
                                act_st_date=act_st_date,
                                act_end_date=act_end_date,
                                completed=completed,
                                **ts_fields(),
                            )

                # ── post-save ─────────────────────────────────────────
                update_eligible_user(plan_mas_id, tenant_id)
                update_activity_deviation(plan_mas_id)
                update_status_for_task(plan_mas_id)

                CbrEntry.objects.filter(
                    id=postdata['cbr_id'], tenant_id=tenant_id
                ).update(plan_revised=1)

        except CbrEntry.DoesNotExist:
            return api_response('false', 1, 'error', 'CBR not found', '', '')
        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')

        return api_response('true', 0, 'success', 'Plan Revised', postdata, '')


# ── 5. UpdateAutoPlanningDatesAPI ─────────────────────────────────────────────

class UpdateAutoPlanningDatesAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, plan_id):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            plan = PlPlanEntryMas.objects.get(id=plan_id, tenant_id=tenant_id)
        except PlPlanEntryMas.DoesNotExist:
            return api_response('false', 1, 'error', 'Plan not found', '', '')

        now      = timezone.now()
        username = request.user.username if request.user.is_authenticated else ''

        def ts_fields():
            return {
                'created_time': now,
                'updated_time': now,
                'created_by':   username,
                'updated_by':   username,
            }

        try:
            with transaction.atomic():

                # ── log existing entry dets ───────────────────────────
                existing_dets = list(
                    PlPlanEntryDet.objects
                    .filter(plan_mas_id=plan_id, tenant_id=tenant_id)
                    .values(
                        'plan_mas_id', 'activity_id', 'sequence',
                        'src_activity_id', 'source_delay', 'duration',
                        'activity_st_date', 'activity_end_date'
                    )
                )
                for d in existing_dets:
                    RevisedPlanEntryDetLog.objects.create(
                        plan_mas_id=d['plan_mas_id'],
                        activity_id=d['activity_id'],
                        sequence=d['sequence'] or 0,
                        src_activity_id=d['src_activity_id'],
                        source_delay=d['source_delay'] or 0,
                        duration=d['duration'] or 0,
                        activity_st_date=d['activity_st_date'],
                        activity_end_date=d['activity_end_date'],
                        session_id='',
                        tenant_id=tenant_id,
                        **ts_fields(),
                    )

                # ── calculate added_days ──────────────────────────────
                cbr = CbrEntry.objects.get(id=plan.cbr_id, tenant_id=tenant_id)

                prev_revised = cbr.last_revised_ex_factory_date \
                    if hasattr(cbr, 'last_revised_ex_factory_date') else None

                if (
                    prev_revised and
                    str(prev_revised) not in ('0000-00-00', 'null', 'None', '')
                    and cbr.revised_ex_factory_date
                ):
                    diff = (cbr.revised_ex_factory_date - prev_revised).days
                else:
                    base = cbr.ex_factory_date
                    diff = (cbr.revised_ex_factory_date - base).days \
                        if cbr.revised_ex_factory_date and base else 0

                added_days = round(diff * 0.7)

                # ── shift unstarted plan user dets ────────────────────
                unstarted_puds = PlanUserDet.objects.filter(
                    plan_mas_id=plan_id,
                    act_st_date=None,
                    tenant_id=tenant_id,
                )
                for pud in unstarted_puds:
                    pud.plan_st_date  = pud.plan_st_date  + timedelta(days=added_days)
                    pud.plan_end_date = pud.plan_end_date + timedelta(days=added_days)
                    pud.save(update_fields=['plan_st_date', 'plan_end_date'])

                # ── shift entry dets for unstarted activities ─────────
                unstarted_act_ids = list(
                    unstarted_puds.values_list('activity_id', flat=True).distinct()
                )
                if unstarted_act_ids:
                    for det in PlPlanEntryDet.objects.filter(
                        plan_mas_id=plan_id,
                        activity_id__in=unstarted_act_ids,
                        tenant_id=tenant_id,
                    ):
                        det.activity_st_date  = det.activity_st_date  + timedelta(days=added_days)
                        det.activity_end_date = det.activity_end_date + timedelta(days=added_days)
                        det.save(update_fields=['activity_st_date', 'activity_end_date'])

                # ── post-save ─────────────────────────────────────────
                update_activity_deviation(plan_id)
                update_status_for_task(plan_id)

                CbrEntry.objects.filter(
                    id=plan.cbr_id, tenant_id=tenant_id
                ).update(plan_revised=1)

        except Exception as e:
            return api_response('false', 1, 'error', str(e), '', '')

        return api_response('true', 0, 'success', 'Plan Updated Successfully', {
            'id':     plan.id,
            'cbr_id': plan.cbr_id,
        }, '')
    
class ListPlanEntryAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        postdata = request.data
        user_id  = request.user.user_id if request.user.is_authenticated else None

        # ── admin check ───────────────────────────────────────────────
        is_admin = (
            PlUserConfigModel.objects
            .filter(user_id=user_id, tenant_id=tenant_id, pl_admin=True)
            .exists()
        )

        # ── base queryset ─────────────────────────────────────────────
        queryset = (
            PlPlanEntryMas.objects
            .select_related('cbr', 'cbr__style', 'cbr__merchant', 'cbr__mm', 'cbr__buyer', 'template')
            .filter(tenant_id=tenant_id)
        )

        # ── filters ───────────────────────────────────────────────────
        cbr_id      = postdata.get('cbr_id')
        merchant_id = postdata.get('merchant_id')
        buyer_id    = postdata.get('buyer_id')
        template_id = postdata.get('template_id')
        list_type   = postdata.get('type')

        if cbr_id and str(cbr_id) not in ('', 'null'):
            queryset = queryset.filter(cbr_id=cbr_id)
        if merchant_id and str(merchant_id) not in ('', 'null'):
            queryset = queryset.filter(cbr__merchant_id=merchant_id)
        if buyer_id and str(buyer_id) not in ('', 'null'):
            queryset = queryset.filter(cbr__buyer_id=buyer_id)
        if template_id and str(template_id) not in ('', 'null'):
            queryset = queryset.filter(template_id=template_id)

        # ── non-admin scope ───────────────────────────────────────────
        if not is_admin and user_id:
            queryset = queryset.filter(
                Q(cbr__merchant__user_id=user_id) |
                Q(cbr__mm__user_id=user_id)
            )
    

        queryset = queryset.order_by('-id')

        # ── pagination ────────────────────────────────────────────────
        total_count = queryset.count()

        limit  = int(postdata.get('limit', 30))
        offset = int(postdata.get('offset', 0))

        queryset = queryset[offset: offset + limit]

        # ── enrich each row ───────────────────────────────────────────
        # fetch first_activity per cbr in bulk via raw (company_config has no model)
        cbr_ids = [p.cbr_id for p in queryset]

        # first_activity_map = {}
        # if cbr_ids:
        #     placeholders = ','.join(['%s'] * len(cbr_ids))
        #     rows = RawQueryService.fetch_all(
        #         f"""
        #         SELECT ce.id AS cbr_id,
        #                IFNULL(cc.first_activity, '') AS first_activity
        #         FROM cbr_entry ce
        #         LEFT JOIN pl_company_config cc
        #                ON cc.cmp_id = CASE WHEN ce.cmp_id != 0 THEN ce.cmp_id
        #                                    ELSE (SELECT cmp_id FROM pl_company_config LIMIT 1) END
        #         WHERE ce.id IN ({placeholders})
        #         """,
        #         cbr_ids
        #     )
        #     first_activity_map = {r['cbr_id']: r['first_activity'] for r in rows}

        data = []
        for plan in queryset:
            cbr = plan.cbr

            style_name = cbr.style.name if cbr.style_id else ''
            cbr_no     = f"{style_name} / {cbr.cbr_no}"

            # first_activity = first_activity_map.get(cbr.id, '')

            first_activity = 1 #hardcoded

            started_cnt = PlanUserDet.objects.filter(
                plan_mas_id=plan.id,
                tenant_id=tenant_id,
            ).exclude(
                activity_id=first_activity
            ).exclude(
                act_st_date=None
            ).count()

            edit_flg = started_cnt == 0

            revised_ex = cbr.revised_ex_factory_date
            revise_flg = (
                cbr.plan_revised == 0 and
                revised_ex and
                str(revised_ex) not in ('0000-00-00', 'None', '')
            )

            data.append({
                'id':                      plan.id,
                'cbr_id':                  plan.cbr_id,
                'cbr_no':                  cbr_no,
                'template_id':             plan.template_id,
                'template_name':           plan.template.name if plan.template_id else '',
                'plan_st_date':            plan.plan_st_date,
                'plan_end_date':           plan.plan_end_date,
                'pre_production_duration': plan.pre_production_duration,
                'production_duration':     plan.production_duration,
                'total_duration':          plan.total_duration,
                'ratio':                   plan.ratio,
                'style_id':                cbr.style_id,
                'style':                   style_name,
                'buyer_style_no':          cbr.buyer_style_no or '',
                'merchant_id':             cbr.merchant_id,
                'merchant':                cbr.merchant.name if cbr.merchant_id else '',
                'mm_id':                   cbr.mm_id,
                'mm':                      cbr.mm.name if cbr.mm_id else '',
                'buyer_id':                cbr.buyer_id,
                'buyer':                   cbr.buyer.name if cbr.buyer_id else '',
                'plan_revised':            cbr.plan_revised,
                'revised_ex_factory_date': revised_ex,
                'edit_flg':                edit_flg,
                'revise_flg':              revise_flg,
            })

        return api_response('false', 0, 'success', '', {
            'data':  data,
            'total': total_count,
        }, '')