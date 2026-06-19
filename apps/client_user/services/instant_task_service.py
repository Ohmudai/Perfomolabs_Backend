
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import  PlUserInstantDetModel
from apps.client_user.models.planner.pl_product_config import  PlProductConfigModel
from apps.client_user.serializers.planner.pl_product_config import  ProductConfigSerializer
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.planner.pl_company_config import PlCmpConfigModel
from apps.client_user.models.Common.activity_mas import ActivityMas
from datetime import date, timedelta
from datetime import timedelta
from django.utils import timezone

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
        return 'background-color: #FFE352; color:black;padding: 4px; border-radius: 5px'

    elif status in ['Delay', 'Over Delay']:
        return 'background-color: #FF6B6B; color:white;padding: 4px; border-radius: 5px'

    elif status in ['Delay Completed', 'Over Delay Completed']:
        return 'background-color: #FFB367; color:black;padding: 4px; border-radius: 5px'

    elif status == 'OnTime Completed':
        return 'background-color: #28A745; color:black;padding: 4px; border-radius: 5px'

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

    query = "select  plan_st_date,plan_end_date,activity_id,act_st_date,act_end_date,IFNULL(DATEDIFF(IFNULL(act_st_date, CURDATE()), plan_st_date), 0) AS start_deviation,IFNULL(DATEDIFF(IFNULL(act_end_date, CURDATE()), plan_end_date), 0) AS end_deviation  from pl_user_instant_det  left join activity_mas on activity_mas.id = pl_user_instant_det.activity_id where activity_mas.type = 'pre_production' and pl_user_instant_det.id = %s;"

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




def update_eligible_user(plan_mas_id, tenant_id, cmp_id):
    
    tasks = list(PlanUserDet.objects.filter(plan_mas_id=plan_mas_id))

    if not tasks:
        return {'status': False, 'activity_id': None}

    # ── fetch config once ─────────────────────────────────────
    config = PlCmpConfigModel.objects.filter(cmp_id = cmp_id, tenant_id=tenant_id).values('outward_person_id').first()
    
    courier_user  = config['outward_person_id'] if config else None   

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

        elif t.activity_behavior == 'internal_receipt':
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

        else :

            spl_user = ActivityMas.objects.filter(id=t.activity_id).values('user_id').first()
 
            eligible_user = spl_user['user_id'] if spl_user else None


        if not eligible_user:
            return {'status': False, 'activity_id': t.activity_id}

        PlanUserDet.objects.filter(id=t.id).update(eligible_user_id=eligible_user)

    return {'status': True, 'activity_id': last_activity_id}

def update_status_for_task(id) :
    
    today = timezone.now().date()

    records = (
        PlUserInstantDetModel.objects
        .filter( id=id,activity__type='pre_production')
        .values(
            'id',
            'plan_st_date',
            'plan_end_date',
            'act_st_date',
            'act_end_date'
        )
    )

    for data in records:

        status = ""

        # Started
        if data['act_st_date']:

            # Completed
            if data['act_end_date']:

                plan_end = data['plan_end_date']
                act_end = data['act_end_date']

                if act_end <= plan_end + timedelta(days=3):
                    status = "OnTime Completed"
                else:
                    status = "Delay Completed"

            # Started but not completed
            else:

                plan_end = data['plan_end_date']

                if today < plan_end:
                    status = "Upcoming"
                elif today <= plan_end + timedelta(days=3):
                    status = "Today"
                else:
                    status = "Delay"

        # Not started
        else:

            plan_start = data['plan_st_date']

            if today < plan_start:
                status = "Upcoming"
            elif today <= plan_start + timedelta(days=3):
                status = "Today"
            else:
                status = "Delay"

        PlUserInstantDetModel.objects.filter(id=data['id']).update(
            status=status
        )   
    

def update_all_task_status_instant(tenant_id):

    today = timezone.now().date()

    records = (
        PlUserInstantDetModel.objects
        .filter( tenant_id=tenant_id,activity__type='pre_production')
        .values(
            'id',
            'plan_st_date',
            'plan_end_date',
            'act_st_date',
            'act_end_date'
        )
    )

    for data in records:

        status = ""

        # Started
        if data['act_st_date']:

            # Completed
            if data['act_end_date']:

                plan_end = data['plan_end_date']
                act_end = data['act_end_date']

                if act_end <= plan_end + timedelta(days=3):
                    status = "OnTime Completed"
                else:
                    status = "Delay Completed"

            # Started but not completed
            else:

                plan_end = data['plan_end_date']

                if today < plan_end:
                    status = "Upcoming"
                elif today <= plan_end + timedelta(days=3):
                    status = "Today"
                else:
                    status = "Delay"

        # Not started
        else:

            plan_start = data['plan_st_date']

            if today < plan_start:
                status = "Upcoming"
            elif today <= plan_start + timedelta(days=3):
                status = "Today"
            else:
                status = "Delay"

        PlUserInstantDetModel.objects.filter(id=data['id']).update(
            status=status
        )