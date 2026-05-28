
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas, PlPlanEntryDet
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas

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

