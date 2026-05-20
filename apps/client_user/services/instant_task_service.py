
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import  PlUserInstantDetModel
# services/common_service.py
from django.db.models import Max

from datetime import  timedelta
from django.utils import timezone

from apps.client_user.services.raw_query_service import RawQueryService


def get_max_task_no():

    max_no = PlInstantTaskMasModel.objects.aggregate(max_no=Max("instant_no"))["max_no"]

    return max_no + 1 if max_no else 1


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