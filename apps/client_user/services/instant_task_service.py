
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import  PlUserInstantDetModel
from apps.client_user.models.planner.pl_product_config import  PlProductConfigModel
from apps.client_user.serializers.planner.pl_product_config import  ProductConfigSerializer
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.planner.pl_company_config import PlCmpConfigModel
from apps.client_user.models.Common.activity_mas import ActivityMas
from datetime import date, timedelta

# services/common_service.py
from django.db.models import Max

from datetime import  timedelta
from django.utils import timezone

from apps.client_user.services.raw_query_service import RawQueryService


def get_max_task_no():

    max_no = PlInstantTaskMasModel.objects.aggregate(max_no=Max("instant_no"))["max_no"]

    return max_no + 1 if max_no else 1


def get_color_css(status):
      
    if status in ['OnTime', 'Upcoming', 'Today']:
        return 'background-color: #FFE352; color:black'

    elif status in ['Delay', 'Over Delay']:
        return 'background-color: #FF6B6B; color:white'

    elif status in ['Delay Completed', 'Over Delay Completed']:
        return 'background-color: #FFB367; color:black'

    elif status == 'OnTime Completed':
        return 'background-color: #28A745; color:black'

    return ''


def update_issue_entry_id(id):

    query = "select id, activity_behavior,activity_id, src_activity_id, instant_mas_id from pl_user_instant_det where  id = %s;"

    data = RawQueryService.fetch_all(query, [id])

    if not data:
        return

    actBehavior = data[0]

    issue_entry_id = 0 

    if actBehavior['activity_behavior'] == 'normal' :

      issue_entry_id = actBehavior['id']
    
    elif actBehavior['activity_behavior'] == 'internal_issue' :

        q1 = "select id as issue_entry_id from pl_user_instant_det where  instant_mas_id = %s and src_activity_id = %s;"

        issue_data = RawQueryService.fetch_one(q1, [actBehavior['instant_mas_id'], actBehavior['activity_id']])

        issue_entry_id = issue_data['issue_entry_id']

    elif actBehavior['activity_behavior'] == 'internal_receipt' :

        q2 = "select id as issue_entry_id from pl_user_instant_det where  instant_mas_id = %s and activity_id = %s;"

        rec_data = RawQueryService.fetch_one(q2, [actBehavior['instant_mas_id'], actBehavior['src_activity_id']])
        
        issue_entry_id = rec_data['issue_entry_id']

    PlUserInstantDetModel.objects.filter(id=id).update(issue_entry_id=issue_entry_id)
    



def update_task_status(id):

    query = "select pl_user_instant_det.activity_behavior,  pl_user_instant_det.id, pl_user_instant_det.id as qr_id,  pl_user_instant_det.issue_entry_id, user_id, plan_st_date,plan_end_date,activity_id,act_st_date,act_end_date,IFNULL(DATEDIFF(IFNULL(act_st_date, CURDATE()), plan_st_date), 0) AS start_deviation,IFNULL(DATEDIFF(IFNULL(act_end_date, CURDATE()), plan_end_date), 0) AS end_deviation,reject_cnt  from pl_user_instant_det  left join activity_mas on activity_mas.id = pl_user_instant_det.activity_id where activity_mas.type = 'pre_production' and pl_user_instant_det.id = %s;"

    data = RawQueryService.fetch_all(query, [id])

    if not data:
        return

    data = data[0]
    
    today = timezone.now().date()

    status = ""
    deviation = 0

    # If actual start date exists
    if data['act_st_date']:

        # If actual end date exists
        if data['act_end_date']:

            plan_end = data['plan_end_date']
            act_end = data['act_end_date']

            plan_plus_3 = plan_end + timedelta(days=3)

            if act_end <= plan_plus_3:
                status = "OnTime Completed"
            else:
                plan_plus_7 = plan_end + timedelta(days=7)

                if act_end <= plan_plus_7:
                    status = "Delay Completed"
                else:
                    status = "Delay Completed"

        else:
            # Started but not completed
            plan_date = data['plan_end_date']

            if today < plan_date:
                status = "Upcoming"

            else:
                plan_plus_3 = plan_date + timedelta(days=3)

                if today <= plan_plus_3:
                    status = "Today"
                else:
                    plan_plus_7 = plan_date + timedelta(days=7)

                    if today <= plan_plus_7:
                        status = "Delay"
                    else:
                        status = "Delay"

        deviation = max(0, data['end_deviation'])

    else:
        # Not started
        plan_date = data['plan_st_date']

        if today < plan_date:
            status = "Upcoming"

        else:
            plan_plus_3 = plan_date + timedelta(days=3)

            if today <= plan_plus_3:
                status = "Today"
            else:
                plan_plus_7 = plan_date + timedelta(days=7)

                if today <= plan_plus_7:
                    status = "Delay"
                else:
                    status = "Delay"

        deviation = max(0, data['start_deviation'])

    # Update record
    PlUserInstantDetModel.objects.filter(id=id).update(
        status=status,
        act_deviation=deviation
    )

@staticmethod
def get_product_config(tenant_id):

    product = PlProductConfigModel.objects.filter(tenant_id=tenant_id).first()

    if not product:
        return None

    serializer = ProductConfigSerializer(product)

    return serializer.data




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

        print(eligible_user)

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