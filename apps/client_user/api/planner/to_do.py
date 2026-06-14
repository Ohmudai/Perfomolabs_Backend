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
from apps.client_user.services.instant_task_service import get_color_css
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from django.db import transaction
import json

from datetime import date
from django.db import connection
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.models.user.users import User

from apps.client_user.serializers.planner.pl_todo import UseTodoSerializer
from django.db.models import Q
from django.db.models.expressions import RawSQL
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel




def dict_fetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def dict_fetchone(cursor):
    row = cursor.fetchone()
    if row is None:
        return None
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))


def get_user_name(user_id):
    if not user_id:
        return ""
    with connection.cursor() as cur:
        cur.execute("SELECT username FROM users WHERE user_id = %s", [user_id])
        row = cur.fetchone()
    return row[0] if row else ""


def get_color_code_for_status(status_value):
    mapping = {
        "Today":      "badge-warning",
        "Delay":      "badge-danger",
        "Over Delay": "badge-dark",
        "Upcoming":   "badge-info",
    }
    return mapping.get(status_value, "badge-secondary")


class GetToDoListAPI(APIView,UserMixin):

    def post(self, request):

        post_data = request.data
     
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        current_user_id, error = self.get_current_user(request)

        # getting reporing users

        reporting_users = PlUserConfigModel.objects.filter(reporting_to=current_user_id,tenant_id = tenant_id).values_list('user_id', flat=True)
        admin = PlUserConfigModel.objects.get(user_id=current_user_id,tenant_id = tenant_id).pl_admin

        if admin == True :
            
            queryset = PlanUserDet.objects.filter(completed=0, activity__type='pre_production',cbr__completed=0, tenant_id = tenant_id)

        else : 
            
            queryset = PlanUserDet.objects.filter(completed=0, activity__type='pre_production',cbr__completed=0, tenant_id = tenant_id).filter(Q(user_id=current_user_id) | Q(user_id__in = reporting_users))
            
        search =  post_data.get('search')

        if search :
           queryset = queryset.filter(
                Q(plan_mas__cbr__cbr_no__icontains=search) |
                Q(plan_mas__cbr__style__name__icontains=search) |
                Q(plan_mas__cbr__buyer__name__icontains=search) |
                Q(activity__name__icontains=search) |
                Q(user__username__icontains=search) |
                Q(eligible_user__username__icontains=search)
            )
           
        sort_model = post_data.get('sortModel', [])

        sort_mapping = {
            '0': 'plan_mas__cbr__cbr_no',
            '1': 'plan_mas__cbr__style__name',
        }

        if sort_model:
            col_id = sort_model[0].get('colId')
            sort_dir = sort_model[0].get('sort')

            field_name = sort_mapping.get(col_id)

            if field_name:

                if sort_dir == 'desc':
                    field_name = f'-{field_name}'
                    
            print(field_name)
            queryset = queryset.order_by(field_name)

        else:
            queryset = queryset.order_by('id')

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = UseTodoSerializer(result_page, many=True)

        for dt in serializer.data : 

            dt['status_css'] = get_color_css(dt['order_status'])

            if dt['activity_behavior'] == 'internal_receipt' :

                k = PlanUserDet.objects.filter(plan_mas_id = dt['plan_mas_id'], issue_entry_id = dt['id'], color_id = dt['color_id']).first()

                if k and k.id:

                    dt['qr_id'] = f"{k.id}/normal"
              
                else : 
                    dt['qr_id'] = f"{dt['id']}/normal"
            else :
                dt['qr_id'] = f"{dt['id']}/normal"		
        
        return api_response('false',queryset.count(), '','', serializer.data,'',200)


# class GetToDoListAPI(APIView):

#     permission_classes = [AllowAny]
#     authentication_classes = []

#     def post(self, request):

#         user_id = request.data.get("user_id")
#         admin   = request.data.get("admin", True)

#         courier_user          = request.data.get("courier_user")
#         file_hand_over_person = request.data.get("file_hand_over_person")
#         grey_booking_person   = request.data.get("grey_booking_person")

#         limit  = int(request.data.get("limit", 30))
#         offset = int(request.data.get("offset", 0))

#         # ── Main query ──────────────────────────────────────────────────
#         sql = """
#             SELECT
#                 pl_plan_user_det.activity_behavior,
#                 pl_plan_user_det.id,
#                 pl_plan_user_det.id                                                    AS qr_id,
#                 pl_plan_user_det.issue_entry_id,
#                 pl_plan_user_det.order_status                                          AS status,
#                 user_id,
#                 plan_st_date,
#                 plan_end_date,
#                 activity_id,
#                 src_activity_id,
#                 plan_mas_id,
#                 cbr_id,
#                 act_st_date,
#                 act_end_date,
#                 IFNULL(DATEDIFF(IFNULL(act_st_date, CURDATE()), plan_st_date), 0)  AS start_deviation,
#                 IFNULL(DATEDIFF(IFNULL(act_end_date, CURDATE()), plan_end_date), 0) AS end_deviation,              
#                 reject_cnt,
#                 color_id,
#                 act_deviation,
#                 total_deviation,
#                 order_deviation
#             FROM pl_plan_user_det
#             LEFT JOIN activity_mas ON activity_mas.id = pl_plan_user_det.activity_id
#             LEFT JOIN cbr_entry    ON cbr_entry.id    = pl_plan_user_det.cbr_id
#             WHERE
#                 ifnull(pl_plan_user_det.completed,0) = '0'
#                 AND activity_mas.type   = 'pre_production'
#                 AND cbr_entry.completed = 0              
#                 AND cbr_id IN (SELECT id FROM cbr_entry WHERE completed = 0)
#             ORDER BY
#                 CASE pl_plan_user_det.order_status
#                     WHEN 'Today'      THEN 1
#                     WHEN 'Delay'      THEN 2
#                     WHEN 'Over Delay' THEN 3
#                     WHEN 'Upcoming'   THEN 4
#                     ELSE 5
#                 END
#         """

#         with connection.cursor() as cur:
#             cur.execute(sql)
#             send_data = dict_fetchall(cur)

#         # ── First pass — pending activity ───────────────────────────────
#         for d in send_data:
#             d["deviation"]       = d["act_deviation"]
#             d["total_deviation"] = d["order_deviation"]
#             d["status_css"]      = get_color_code_for_status(d["status"])

#             with connection.cursor() as cur:
#                 cur.execute(
#                     """
#                     SELECT activity_id AS pending_activity_id,
#                            pl_plan_user_det.id AS plan_user_det_id
#                     FROM   pl_plan_user_det
#                     LEFT JOIN activity_mas ON activity_mas.id = pl_plan_user_det.activity_id
#                     WHERE  ifnull(act_end_date,'0000-00-00') = '0000-00-00'
#                       AND  activity_mas.type = 'pre_production'
#                       AND  cbr_id = %s
#                     ORDER BY plan_st_date, plan_end_date
#                     LIMIT  1
#                     """,
#                     [d["cbr_id"]],
#                 )
#                 pending = dict_fetchone(cur)

#             d["pending_activity_id"] = pending["pending_activity_id"] if pending else 0
#             d["plan_user_det_id"]    = pending["plan_user_det_id"]    if pending else 0

#             if d["pending_activity_id"]:
#                 with connection.cursor() as cur:
#                     cur.execute(
#                         "SELECT name FROM activity_mas WHERE id = %s",
#                         [d["pending_activity_id"]],
#                     )
#                     act_row = dict_fetchone(cur)
#                 d["pending_activity_name"] = act_row["name"] if act_row else ""
#             else:
#                 d["pending_activity_name"] = ""

#         total_count = len(send_data)
#         paginated   = send_data[offset: offset + limit]

#         for d in paginated:
#             cbr_id      = d["cbr_id"]
#             activity_id = d["activity_id"]
#             plan_mas_id = d["plan_mas_id"]
#             color_id    = d["color_id"]

#             # QR / barcode id
#             if d["activity_behavior"] == "internal_receipt":
#                 with connection.cursor() as cur:
#                     cur.execute(
#                         """
#                         SELECT id FROM pl_plan_user_det
#                         WHERE  plan_mas_id    = %s
#                           AND  issue_entry_id = %s
#                           AND  color_id       = %s
#                         """,
#                         [plan_mas_id, d["id"], color_id],
#                     )
#                     k = cur.fetchone()
#                 d["qr_id"] = f"{k[0]}/normal" if k else f"{d['id']}/normal"
#             else:
#                 d["qr_id"] = f"{d['id']}/normal"

#             # Eligible user
#             behavior = d["activity_behavior"]

#             if behavior == "normal":
#                 d["eligible_user"] = get_user_name(courier_user)

#             elif behavior == "internal_issue":
#                 with connection.cursor() as cur:
#                     cur.execute(
#                         """
#                         SELECT user_id FROM pl_plan_user_det
#                         WHERE  plan_mas_id       = %s
#                           AND  src_activity_id       = %s
#                           AND  color_id           = %s
#                           AND  activity_behavior  = 'internal_receipt'
#                         """,
#                         [plan_mas_id, activity_id, color_id],
#                     )
#                     rec_user = cur.fetchone()

#                 if rec_user:
#                     d["eligible_user"] = get_user_name(rec_user[0])
#                 elif str(activity_id) == "15":
#                     d["eligible_user"] = get_user_name(file_hand_over_person)
#                 elif str(activity_id) == "10055":
#                     d["eligible_user"] = get_user_name(grey_booking_person)
#                 else:
#                     d["eligible_user"] = get_user_name(d["user_id"])

#             else:
#                 with connection.cursor() as cur:
#                     cur.execute(
#                         "SELECT clr_wise_activity FROM activity_mas WHERE id = %s",
#                         [d["src_activity_id"]],
#                     )
#                     clr_row = cur.fetchone()
#                 color_check = clr_row[0] if clr_row else "0"

#                 if color_check == "1":
#                     with connection.cursor() as cur:
#                         cur.execute(
#                             """
#                             SELECT user_id FROM pl_plan_user_det
#                             WHERE  plan_mas_id  = %s
#                               AND  activity_id  = %s
#                               AND  color_id     = %s
#                             """,
#                             [plan_mas_id, d["src_activity_id"], color_id],
#                         )
#                         issue_user = cur.fetchone()
#                 else:
#                     with connection.cursor() as cur:
#                         cur.execute(
#                             """
#                             SELECT user_id FROM pl_plan_user_det
#                             WHERE  plan_mas_id = %s
#                               AND  activity_id = %s
#                             """,
#                             [plan_mas_id, d["src_activity_id"]],
#                         )
#                         issue_user = cur.fetchone()

#                 d["eligible_user"] = get_user_name(issue_user[0]) if issue_user else ""

#             d["admin"] = admin
#             d["user"]  = get_user_name(d["user_id"])

          
#             with connection.cursor() as cur:
#                 cur.execute(
#                     """
#                     SELECT cbr_no, style_id, buyer_style_no,
#                             buyer_id, mm_id, ex_factory_date
#                     FROM   cbr_entry WHERE id = %s
#                     """,
#                     [cbr_id],
#                 )
#                 cbr_det = dict_fetchone(cur)

#             if cbr_det:
#                 with connection.cursor() as cur:
#                     cur.execute("SELECT name FROM order_style_no WHERE id = %s", [cbr_det["style_id"]])
#                     style_row = cur.fetchone()
#                 style_name = style_row[0] if style_row else ""

#                 d["cbr_no"]          = f"{style_name} / {cbr_det['cbr_no']}"
#                 d["buyer_style_no"]  = cbr_det["buyer_style_no"]
#                 d["ex_factory_date"] = cbr_det["ex_factory_date"]

#                 with connection.cursor() as cur:
#                     cur.execute("SELECT name FROM buyer_mas WHERE id = %s", [cbr_det["buyer_id"]])
#                     buyer_row = cur.fetchone()
#                 d["buyer"] = buyer_row[0] if buyer_row else ""

#                 with connection.cursor() as cur:
#                     cur.execute(
#                         "SELECT name FROM marketing_manager_mas WHERE id = %s",
#                         [cbr_det["mm_id"]],
#                     )
#                     mm_row = cur.fetchone()
#                 d["mm"] = mm_row[0] if mm_row else ""
#             else:
#                 d["cbr_no"] = d["buyer_style_no"] = d["buyer"] = d["mm"] = ""
#                 d["ex_factory_date"] = None

#             with connection.cursor() as cur:
#                 cur.execute(
#                     "SELECT name, responsible_id FROM activity_mas WHERE id = %s",
#                     [activity_id],
#                 )
#                 act = dict_fetchone(cur)

#             d["activity_name"]  = act["name"]           if act else ""
#             d["responsible_id"] = act["responsible_id"] if act else ""

#             if color_id and color_id != 0:
#                 with connection.cursor() as cur:
#                     cur.execute("SELECT name FROM color_mas WHERE id = %s", [color_id])
#                     color_row = cur.fetchone()
#                 color_name     = color_row[0] if color_row else ""
#                 d["color"]         = color_name
#                 d["activity_name"] = f"{d['activity_name']}-{color_name}"
#             else:
#                 d["color"] = None

#             if d["responsible_id"]:
#                 with connection.cursor() as cur:
#                     cur.execute(
#                         "SELECT name FROM responsibility_mas WHERE id = %s",
#                         [d["responsible_id"]],
#                     )
#                     resp_row = cur.fetchone()
#                 d["responsible_name"] = resp_row[0] if resp_row else ""
#             else:
#                 d["responsible_name"] = ""

#             d["notes_cnt"] =  0

#         return api_response(
#             'false', 0, 'success', '',
#             {'data': paginated, 'total': total_count},
#             ''
#         )