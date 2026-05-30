
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas, PlPlanEntryDet
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.planner.pl_activity_rej_det import PlActivityRejDet
from apps.client_user.utils.task_helpers import (update_act_deviation_single,update_status_single)

# services/common_service.py
from django.db.models import Max

from datetime import  timedelta
from django.utils import timezone

from apps.client_user.services.raw_query_service import RawQueryService


def get_parent_chain(start_activity_id,cbr_id):
      
    chain = []
    current_id = start_activity_id

    while True:
        plan_user = PlanUserDet.objects.filter(
            activity_id=current_id,
            cbr_id=cbr_id
        ).values('src_activity').first()

        if not plan_user or not plan_user['src_activity']:
            break

        src_activity = plan_user['src_activity']

        plan_entry = PlPlanEntryMas.objects.filter(
            cbr_id=cbr_id
        ).values('id').first()

        if not plan_entry:
            break

        plan_mas_id = plan_entry['id']

        child_count = PlPlanEntryDet.objects.filter(
            src_activity=src_activity,
            plan_mas_id=plan_mas_id
        ).count()

        if child_count > 1:
            break

        pre_production = ActivityMas.objects.filter(
            id=src_activity
        ).exclude(
            type='pre_production',
            approval='yes',
            activity_behavior='normal'
        ).count()

        if pre_production >= 1:
            break

        chain.append(src_activity)
        current_id = src_activity

    return chain



def updation_for_rej_task (id,activity_id, cbr_id,color_id) :

    single_child_chain = get_parent_chain(activity_id, cbr_id)

    # Add current activity
    single_child_chain.append(activity_id)

    # Get records from PlanUserDet
    plan_users = PlanUserDet.objects.filter(
        cbr_id = cbr_id,
        activity_id__in = single_child_chain,
        color_id = color_id
    )

    # Insert into ActivityRejectionDet
    rejection_records = []

    for obj in plan_users:
        rejection_records.append( PlActivityRejDet(
                activity_entry_id= id,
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
        cbr_id=cbr_id,
        activity_id__in=single_child_chain,
        color_id=color_id
    ).update(
        act_st_date=None,
        act_end_date=None,
        completed=0,
        reject_cnt=F('reject_cnt') + 1
    )


    # Get plan ids
    plan_ids = list(
        PlanUserDet.objects.filter(
            cbr_id=cbr_id,
            activity_id__in=single_child_chain,
            color_id=color_id
        )
        .order_by('id')
        .values('id')
    )


    # Get current task id
    current_plan = PlanUserDet.objects.filter(
        cbr_id=cbr_id,
        activity_id=activity_id,
        color_id=color_id
    ).first()

    for pl in plan_ids :
            
        update_act_deviation_single(pl['id'])
        update_status_single(pl['id'])