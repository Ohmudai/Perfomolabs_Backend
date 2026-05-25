from datetime import date, timedelta
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas


# ─────────────────────────────────────────────
# Deviation Update
# ─────────────────────────────────────────────

def update_deviation_for_task(save_ud):
    task = PlanUserDet.objects.filter(id=save_ud).values('plan_mas_id').first()
    if not task:
        return
    update_activity_deviation(task['plan_mas_id'])


def update_activity_deviation(plan_mas_id):
    pre_prod_ids = list(
        ActivityMas.objects
        .filter(type='pre_production')
        .values_list('id', flat=True)
    )

    plan_dets = list(
        PlanUserDet.objects
        .filter(plan_mas_id=plan_mas_id, activity_id__in=pre_prod_ids)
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
        det_id       = det['id']
        src_act_id   = det['src_activity_id']
        completed    = det['completed']
        act_st_date  = det['act_st_date']
        act_end_date = det['act_end_date']
        plan_st_date = det['plan_st_date']
        plan_end_date= det['plan_end_date']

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


# ─────────────────────────────────────────────
# Status Update
# ─────────────────────────────────────────────

def get_status_for_plan_activity(save_ud):
    task = PlanUserDet.objects.filter(id=save_ud).values('plan_mas_id').first()
    if not task:
        return
    update_status_for_task(task['plan_mas_id'])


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


# ─────────────────────────────────────────────
# Pre-prod Completion Check
# ─────────────────────────────────────────────

def check_and_update_pre_prod_completion(cbr_id, activity_id, tenant_id):
    from apps.client_user.models.config.project_config import ProjectConfig
    pre_prod_last_activity = ProjectConfig.get_project_pre_prod_last_activity(tenant_id)
    if str(activity_id) == str(pre_prod_last_activity):
        PlPlanEntryMas.objects.filter(cbr_id=cbr_id).update(pre_prod_cmplted=1)


# ─────────────────────────────────────────────
# Single Child Parent Chain
# ─────────────────────────────────────────────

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