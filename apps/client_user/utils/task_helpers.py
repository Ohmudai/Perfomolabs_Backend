from datetime import date, timedelta
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
import json
from django.db.models.functions import Coalesce
from django.db.models import Value
from apps.client_user.models.fabric.order_entry import CbrEntry


def update_act_deviation_single(id):

    plan_dets = list( PlanUserDet.objects.filter(id=id).values('id', 'plan_mas_id', 'activity_id', 'src_activity_id','color_id', 'completed', 'act_st_date', 'act_end_date','plan_st_date', 'plan_end_date', 'total_deviation'))

    today = date.today()

    for det in plan_dets:
        det_id       = det['id']
        src_act_id   = det['src_activity_id']
        completed    = det['completed']
        act_st_date  = det['act_st_date']
        act_end_date = det['act_end_date']
        plan_st_date = det['plan_st_date']
        plan_end_date= det['plan_end_date']
        plan_mas_id= det['plan_mas_id']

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
            if completed == 0 and not_started:
                deviation       = (today - plan_st_date).days if not act_st_date else (act_st_date - plan_st_date).days
                deviation       = max(deviation, 0)
                act_deviation   = total_deviation = order_deviation = deviation
            else:
                ref_date        = act_end_date or today
                deviation       = (ref_date - plan_end_date).days
                act_deviation   = total_deviation = order_deviation = deviation

        else:
            src_count = PlanUserDet.objects.filter(
                plan_mas_id=plan_mas_id,
                activity_id=src_act_id
            ).count()

            if completed == 0 and not_started:
                if src_count > 1:
                    src_row = (
                        PlanUserDet.objects
                        .filter(plan_mas_id=plan_mas_id, activity_id=src_act_id, color_id=det['color_id'])
                        .values('total_deviation', 'completed')
                        .first()
                    )
                else:
                    src_row = (
                        PlanUserDet.objects
                        .filter(plan_mas_id=plan_mas_id, activity_id=src_act_id)
                        .values('total_deviation', 'completed')
                        .first()
                    )

                src_delay        = (src_row['total_deviation'] or 0) if src_row else 0
                src_completed    = src_row['completed'] if src_row else 0
                adjusted_plan_st = plan_st_date + timedelta(days=src_delay)
                ref_date         = act_st_date or today
                start_deviation  = (ref_date - adjusted_plan_st).days

                act_deviation   = start_deviation if src_completed != 0 else 0
                total_deviation = (src_delay + start_deviation) if src_completed != 0 else 0
                order_deviation = max((ref_date - plan_st_date).days, 0)

            else:
                if src_count > 1:
                    src_row = (
                        PlanUserDet.objects
                        .filter(plan_mas_id=plan_mas_id, activity_id=src_act_id, color_id=det['color_id'])
                        .values('total_deviation')
                        .first()
                    )
                else:
                    src_row = (
                        PlanUserDet.objects
                        .filter(plan_mas_id=plan_mas_id, activity_id=src_act_id)
                        .values('total_deviation')
                        .first()
                    )

                src_delay         = (src_row['total_deviation'] or 0) if src_row else 0
                adjusted_plan_end = plan_end_date + timedelta(days=src_delay)
                ref_date          = act_end_date or today
                end_deviation     = (ref_date - adjusted_plan_end).days

                act_deviation   = end_deviation
                total_deviation = src_delay + end_deviation
                order_deviation = (ref_date - plan_end_date).days

        PlanUserDet.objects.filter(id=det_id).update(
            act_deviation   = act_deviation,
            total_deviation = total_deviation,
            order_deviation = order_deviation,
        )


def update_status_single(id):


    plan_dets = list(PlanUserDet.objects.filter(id=id).values('id', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date'))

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
                status = 'OnTime Completed' if today <= plan_end_date + timedelta(days=3) else 'Delay Completed'
            else:
                if today < plan_end_date:
                    status = 'Upcoming'
                elif today <= plan_end_date + timedelta(days=3):
                    status = 'Today'
                else:
                    status = 'Delay'
        else:
            if today < plan_st_date:
                status = 'Upcoming'
            elif today <= plan_st_date + timedelta(days=3):
                status = 'Today'
            else:
                status = 'Delay'

        PlanUserDet.objects.filter(id=det['id']).update(order_status=status)

        update_activity_status_for_task(id)


def update_activity_status_for_task(id):

    data = (
        PlanUserDet.objects
        .filter(id=id)
        .values(
            'id',
            'plan_st_date',
            'plan_end_date',
            'act_st_date',
            'act_end_date',
            'act_deviation',
            'total_deviation'
        )
        .first()
    )

    if not data:
        return False


    act_st_date = data['act_st_date']
    act_end_date = data['act_end_date']
    act_deviation = data['act_deviation']
    total_deviation = data['total_deviation']


    has_act_st = (
        act_st_date 
        and str(act_st_date) != '0000-00-00'
    )

    has_act_end = (
        act_end_date 
        and str(act_end_date) != '0000-00-00'
    )


    # PHP Logic Start
    if has_act_st:

        if has_act_end:

            if act_deviation is not None and act_deviation <= 2:
                status = 'OnTime Completed'

            else:

                if act_deviation is not None and act_deviation <= 5:
                    status = 'Delay Completed'
                else:
                    status = 'Delay Completed'


        else:

            if (
                act_deviation is not None
                and act_deviation <= 0
                and total_deviation is not None
                and total_deviation <= 0
            ):

                status = 'Upcoming'


            else:

                if act_deviation is not None and act_deviation <= 2:

                    status = 'OnTime'

                else:

                    if act_deviation is not None and act_deviation <= 5:
                        status = 'Delay'
                    else:
                        status = 'Delay'


    else:

        if (
            act_deviation is not None
            and act_deviation <= 0
            and total_deviation is not None
            and total_deviation <= 0
        ):

            status = 'Upcoming'


        else:

            if act_deviation is not None and act_deviation <= 2:

                status = 'OnTime'

            else:

                if act_deviation is not None and act_deviation <= 5:
                    status = 'Delay'
                else:
                    status = 'Delay'


    PlanUserDet.objects.filter(id=id).update(
        status=status
    )




def check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id):

    from apps.client_user.models.planner.pl_product_config import PlProductConfigModel

    pre_prod_last_activity = PlProductConfigModel.objects.get(tenant_id = tenant_id).preprod_last_activity_id
    if str(activity_id) == str(pre_prod_last_activity):
        PlPlanEntryMas.objects.filter(cbr_id=cbr_id).update(pre_prod_cmplted=1)



def get_single_child_parent_chain(activity_id, cbr_id):
    chain = []
    current_id = activity_id

    while True:
        parent = (
            PlanUserDet.objects
            .filter(cbr_id=cbr_id)
            .values('src_activity_id', 'activity_id')
            .filter(activity_id=current_id)
            .first()
        )
        if not parent or not parent['src_activity_id']:
            break

        # check if this parent has only one child
        child_count = PlanUserDet.objects.filter(
            cbr_id=cbr_id,
            src_activity_id=parent['src_activity_id']
        ).count()

        if child_count == 1:
            chain.append(parent['src_activity_id'])
            current_id = parent['src_activity_id']
        else:
            break

    return chain



def update_act_deviation_bulk(plan_mas_id):
    
    pre_prod_ids = list(ActivityMas.objects.filter(type='pre_production').values_list('id', flat=True))

    plan_dets = list(PlanUserDet.objects.filter(plan_mas_id=plan_mas_id,activity_id__in=pre_prod_ids).order_by('id').values('id', 'plan_mas_id', 'activity_id', 'src_activity_id','color_id', 'completed', 'act_st_date', 'act_end_date','plan_st_date', 'plan_end_date', 'total_deviation'))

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

        if src_is_sourcing:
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

def update_status_bulk(plan_mas_id):

    pre_prod_ids = list(ActivityMas.objects.filter(type='pre_production').values_list('id', flat=True))

    plan_dets = list(PlanUserDet.objects.filter(plan_mas_id=plan_mas_id, activity_id__in=pre_prod_ids).values('id', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date'))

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

def update_activity_status_for_task_bulk(plan_mas_id=None):

    pre_prod_ids = ActivityMas.objects.filter(
        type='pre_production'
    ).values_list('id', flat=True)

    filters = {
        'activity_id__in': pre_prod_ids
    }

    if plan_mas_id:
        filters['plan_mas_id'] = plan_mas_id

    plan_dets = PlanUserDet.objects.filter(**filters).values(
        'id',
        'act_st_date',
        'act_end_date',
        'act_deviation',
        'total_deviation'
    )

    updates = []

    for det in plan_dets:

        act_st_date = det.get('act_st_date')
        act_end_date = det.get('act_end_date')
        act_deviation = det.get('act_deviation') or 0
        total_deviation = det.get('total_deviation') or 0

        has_act_st = act_st_date and str(act_st_date) != '0000-00-00'
        has_act_end = act_end_date and str(act_end_date) != '0000-00-00'

        # Started
        if has_act_st:

            # Completed
            if has_act_end:

                if act_deviation <= 2:
                    status = 'OnTime Completed'
                else:
                    status = 'Delay Completed'

            # Started but not completed
            else:

                if act_deviation <= 0 and total_deviation <= 0:
                    status = 'Upcoming'
                else:
                    if act_deviation <= 2:
                        status = 'OnTime'
                    else:
                        status = 'Delay'

        # Not started
        else:

            if act_deviation <= 0 and total_deviation <= 0:
                status = 'Upcoming'
            else:
                if act_deviation <= 2:
                    status = 'OnTime'
                else:
                    status = 'Delay'

        updates.append(
            PlanUserDet(
                id=det['id'],
                status=status
            )
        )

    if updates:
        PlanUserDet.objects.bulk_update(
            updates,
            ['status']
        )


def update_all_task_status_plan(tenant_id):


    records = PlPlanEntryMas.objects.filter(
            tenant_id=tenant_id,
            cbr_id__in=CbrEntry.objects.annotate(
                completed_val=Coalesce('completed', Value(0))
            ).filter(
                completed_val=0
            ).values_list('id', flat=True)
        )

    for data in records:

         update_status_bulk(data.id)
         update_activity_status_for_task_bulk(data.id)
         update_act_deviation_bulk(data.id)

       
