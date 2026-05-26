
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import  PlUserInstantDetModel
from apps.client_user.models.planner.pl_product_config import  PlProductConfigModel
from apps.client_user.serializers.planner.pl_product_config import  ProductConfigSerializer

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