from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.db.models import Q, Sum, Max, F
from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin
from apps.client_user.models.fabric.order_entry import CbrEntry
import json
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from django.db.models.functions import Coalesce
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from apps.client_user.models.Common.merchandiser_mas import MerchantMas
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.planner.pl_instant_style_mas import  InstantStyleMasModel
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.models.planner.pl_report_config import PlReportConfigModel
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas
from django.db.models import Count, Sum
from django.db.models import F, Value
from django.db.models.functions import Concat
from django.db.models import F, Value, CharField
from django.db.models.functions import Concat, Cast
from apps.client_user.services.instant_task_service import get_color_css
from django.utils import timezone
from apps.client_user.models.planner.pl_order_progress_mom import PlOrderProgressMom
from django.db.models import Count, Q, Subquery
from apps.client_user.models.planner.pl_product_config import PlProductConfigModel
from core.models import User
from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel


class GetTandASummaryData(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        data = request.data
        user = request.user

        buyer_id = data.get("buyer_id")
        buyer_style_id = data.get("buyer_style_id")
        merchant_id = data.get("merchant_id")
        st_date = data.get("st_date")
        end_date = data.get("end_date")
        activity_ids = data.get("activity_ids", [])

        if activity_ids:

            PlReportConfigModel.objects.update_or_create(
                tenant_id=tenant_id,
                report_id='t_and_a_report',
                defaults={
                    'key_activity_config': json.dumps(activity_ids),
                    'updated_by': user.user_id,
                }
            )

        filters = Q(tenant_id=tenant_id)

        filters &= (
            Q(pre_prod_cmplted=0) |
            Q(pre_prod_cmplted__isnull=True)
        )

        filters &= (
            Q(cbr__completed=0) |
            Q(cbr__completed__isnull=True)
        )

        if buyer_id:
            filters &= Q(cbr__buyer_id=buyer_id)

        if buyer_style_id:
            filters &= Q(cbr__buyer_style_id=buyer_style_id)

        if merchant_id:
            filters &= Q(cbr__merchant_id=merchant_id)

        if st_date:
            filters &= Q(cbr__ex_factory_date__gte=st_date)

        if end_date:
            filters &= Q(cbr__ex_factory_date__lte=end_date)

        # Non Admin Restriction
        # if not user.is_superuser:

        #     filters &= (
        #         Q(cbr__merchant__user_id=user.user_id) |
        #         Q(cbr__mm__user_id=user.user_id)
        #     )

        plans = (
            PlPlanEntryMas.objects
            .filter(filters)
            .select_related(
                'cbr',
                'cbr__buyer',
                'cbr__merchant',
                'cbr__mm',
                'cbr__cmp',
                'cbr__style',
                'cbr__buyer_style'
            )
            .order_by('id')
        )        

        report_config = PlReportConfigModel.objects.filter(
            tenant_id=tenant_id,
            report_id='t_and_a_report'
        ).first()

        if report_config:

            activity_ids = json.loads(report_config.key_activity_config)

            activities = ActivityMas.objects.filter(
                tenant_id=tenant_id,
                id__in=activity_ids
            )

        else:

            activities = ActivityMas.objects.filter(
                tenant_id=tenant_id,
                key_activity=True,
                type='pre_production'
            ).order_by('id')


        response_data = []

        for plan in plans:

            cbr = plan.cbr

            row = {
                "id": plan.id,
                "cbr_id": cbr.id,
                "cbr_no": f"{cbr.style} / {cbr.cbr_no}",
                "buyer_style_no": (
                    cbr.buyer_style_no
                    if cbr.buyer_style_no
                    else (
                        cbr.buyer_style.name
                        if cbr.buyer_style
                        else ""
                    )
                ),
                "merchant": (
                    cbr.merchant.name
                    if cbr.merchant
                    else ""
                ),
                "mm": (
                    cbr.mm.name
                    if cbr.mm
                    else ""
                ),
                "buyer": (
                    cbr.buyer.name
                    if cbr.buyer
                    else ""
                ),
                "unit": (
                    cbr.cmp.name
                    if cbr.cmp
                    else ""
                ),
                "order_qty": cbr.order_qty,
                "sam": cbr.approx_sam,
                "ex_factory_date": cbr.ex_factory_date,
                "headings": []
            }

            for activity in activities:

                plan_user = (
                    PlanUserDet.objects
                    .filter(
                        tenant_id=tenant_id,
                        plan_mas=plan,
                        activity=activity
                    )
                    .first()
                )

                row["headings"].append({
                    "activity_id": activity.id,
                    "activity_name": activity.name,
                    "plan_end_date":
                        plan_user.plan_end_date
                        if plan_user and plan_user.plan_end_date
                        else "",
                    "act_end_date":
                        plan_user.act_end_date
                        if plan_user and plan_user.act_end_date
                        else ""
                })

            response_data.append(row)

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )
    


class GetMMWiseDelayStatusDataAPI(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        data = request.data

        response_data = []

        plans = (
            PlPlanEntryMas.objects
            .filter(tenant_id=tenant_id)
            .filter(
                Q(pre_prod_cmplted=0) |
                Q(pre_prod_cmplted__isnull=True)
            )
            .filter(
                Q(cbr__completed=0) |
                Q(cbr__completed__isnull=True)
            )
            .select_related(
                'cbr',
                'cbr__buyer',
                'cbr__merchant',
                'cbr__mm',
                'cbr__style',
                'cbr__buyer_style'
            )
        )
     
        
        merchant_id = 0
        mm_id = 0

        for plan in plans:

            pending_activity_qs = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=plan.cbr_id,
                    activity__type='pre_production',
                    act_end_date__isnull=True
                )                
                .order_by(
                    'plan_st_date',
                    'plan_end_date'
                )
            )        

            pending_activity = pending_activity_qs.first()

            # if not pending_activity:
            #     continue

            # if (pending_activity.order_deviation or 0) < 7:
            #     continue

            cbr = plan.cbr

            row = {
                "cbr_id": cbr.id,
                "buyer": cbr.buyer.name if cbr.buyer else "",
                "merchant": cbr.merchant.name if cbr.merchant else "",
                "mm": cbr.mm.name if cbr.mm else "",
                "cbr_no": f"{cbr.style} / {cbr.cbr_no}",
                "buyer_style_no": (
                    cbr.buyer_style_no
                    if cbr.buyer_style_no
                    else (
                        cbr.buyer_style.name
                        if cbr.buyer_style
                        else ""
                    )
                ),
                "activity_name": pending_activity.activity.name,
                "plan_st_date": pending_activity.plan_st_date,
                "plan_end_date": pending_activity.plan_end_date,
                "act_st_date": pending_activity.act_st_date,
                "act_end_date": pending_activity.act_end_date,
                "act_deviation": pending_activity.act_deviation,
                "order_deviation": pending_activity.order_deviation,
                "ex_factory_date": cbr.ex_factory_date,
            }

            if cbr.mm_id != mm_id:
                row["show_mm"] = True
                mm_id = cbr.mm_id
            else:
                row["show_mm"] = False

            if cbr.merchant_id != merchant_id:
                row["show_merchant"] = True
                merchant_id = cbr.merchant_id
            else:
                row["show_merchant"] = False

            response_data.append(row)

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )


from django.db.models import (
    Q,
    Count,
    Sum
)
from rest_framework.views import APIView


class GetOrderProgressData(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        data = request.data

        filters = Q(
            tenant_id=tenant_id,         
            activity__type='pre_production',
            cbr__completed=0
        )

        if data.get("cbr_id"):
            filters &= Q(cbr_id=data["cbr_id"])

        if data.get("merchant_id"):
            filters &= Q(cbr__merchant_id=data["merchant_id"])

        if data.get("buyer_id"):
            filters &= Q(cbr__buyer_id=data["buyer_id"])

        if data.get("mm_id"):
            filters &= Q(cbr__mm_id=data["mm_id"])

        if data.get("buyer_style_no"):
            filters &= Q(
                cbr__buyer_style_no=data["buyer_style_no"]
            )

        if data.get("cmp_id"):
            filters &= Q(cbr__cmp_id=data["cmp_id"])

        if data.get("filter_st_date"):
            filters &= Q(
                cbr__ex_factory_date__gte=data["filter_st_date"]
            )

        if data.get("filter_end_date"):
            filters &= Q(
                cbr__ex_factory_date__lte=data["filter_end_date"]
            )
        

        cbr_filters = Q(
            tenant_id=tenant_id
        )

        if data.get("cbr_id"):
            cbr_filters &= Q(id=data["cbr_id"])

        if data.get("merchant_id"):
            cbr_filters &= Q(merchant_id=data["merchant_id"])

        if data.get("buyer_id"):
            cbr_filters &= Q(buyer_id=data["buyer_id"])

        if data.get("mm_id"):
            cbr_filters &= Q(mm_id=data["mm_id"])

        if data.get("buyer_style_no"):
            cbr_filters &= Q(
                buyer_style_no=data["buyer_style_no"]
            )

        if data.get("cmp_id"):
            cbr_filters &= Q(cmp_id=data["cmp_id"])

        if data.get("filter_st_date"):
            cbr_filters &= Q(
                ex_factory_date__gte=data["filter_st_date"]
            )

        if data.get("filter_end_date"):
            cbr_filters &= Q(
                ex_factory_date__lte=data["filter_end_date"]
            )

        plans = (
            CbrEntry.objects
            .filter(cbr_filters)
            .values(
                'id',
                'merchant_id',
                'buyer_id',
                'mm_id',
                'buyer_style_no'
            )
            .annotate(
                total_activity=Count('plan_user_details', distinct=True),
                total_deviation=Coalesce(
                    Sum('plan_user_details__order_deviation'),
                    0
                )
            )
        )

        total_count = plans.count()

        limit = int(data.get("limit", 5))
        offset = int(data.get("offset", 0))

        plans = plans[offset:offset + limit]

        response_data = []


        all_buyer_order_details = list(
            CbrEntry.objects.filter(
                cbr_filters
            )
            .values(
                'buyer_id',
                'buyer__name'
            )
            .annotate(
                total_orders=Count('id'),
                total_order_qty=Sum('order_qty'),
                total_order_value=Sum('order_value')
            )
            .order_by('buyer__name')
        )

       

        summary = CbrEntry.objects.filter(
            cbr_filters
        ).aggregate(
            total_cbr_count=Count('id'),
            total_order_value=Sum('order_value')
        )

        summary['total_order_value_cr'] = round(
            (summary['total_order_value'] or 0) / 10000000,
            2
        )


        all_order_details = list(
            CbrEntry.objects.filter(
               cbr_filters
            ).annotate(
                display_cbr_no=Concat(
                    F('style__name'),
                    Value(' / '),
                    Cast('cbr_no', CharField()),
                    output_field=CharField()
                )
            ).values(
                'id',
                'display_cbr_no',
                'order_qty',
                'order_value',
                'buyer__name',
                'buyer_style__name',
                'style_type__name',
                'merchant__name',
                'mm__name',
                'cmp__name',
                'ex_factory_date',
            )
        )


        summary1 = CbrEntry.objects.filter(
          cbr_filters
        ).filter(
            Q(plan_id__isnull=True) | Q(plan_id=0)
        ).aggregate(
            total_cbr_count=Count('id'),
            total_order_value=Sum('order_value')
        )       


        all_tand_pending_order = list(
            CbrEntry.objects.filter(
              cbr_filters
            ).filter(
                Q(plan_id__isnull=True) | Q(plan_id=0)
            ).annotate(
                display_cbr_no=Concat(
                    F('style__name'),
                    Value(' / '),
                    Cast('cbr_no', CharField()),
                    output_field=CharField()
                )
            ).values(
                'id',
                'display_cbr_no',
                'order_qty',
                'order_value',
                'buyer__name',
                'buyer_style__name',
                'style_type__name',
                'merchant__name',
                'mm__name',
                'cmp__name',
                'ex_factory_date',
                'ord_rec_date',
            )
        )

        fho_activity_ids = PlProductConfigModel.objects.filter(
            tenant_id=tenant_id
        ).values('fho_activity_id')
        
        pcd_summary = PlanUserDet.objects.filter(
            filters,
            activity_id__in=Subquery(fho_activity_ids)
        ).aggregate(
            meet=Count(
                'id',
                filter=Q(order_status__in=[
                    'OnTime Completed',
                    'Today',
                    'OnTime'
                ])
            ),
            delayed=Count(
                'id',
                filter=Q(order_status__in=[
                    'Delay Completed',
                    'Delay'
                ])
            ),
            pending=Count(
                'id',
                filter=Q(order_status='Upcoming')
            )
        )

        meet = pcd_summary['meet'] or 0
        delayed = pcd_summary['delayed'] or 0
        pending = pcd_summary['pending'] or 0

        total = meet + delayed + pending

        meet_percent = round((meet / total) * 100, 1) if total else 0
        delayed_percent = round((delayed / total) * 100, 1) if total else 0
        pending_percent = round((pending / total) * 100, 1) if total else 0

        for plan in plans:

            cbr = (
                CbrEntry.objects
                .select_related(
                    'buyer',
                    'merchant',
                    'mm',
                    'cmp',
                    'style',
                    'currency',
                    'buyer_style',
              )
                .get(id=plan['id'])
            )

            total_act = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr.id,
                    activity__type='pre_production'
                )
                .count()
            )

            completed = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr.id,
                    activity__type='pre_production',
                    completed=1
                )
                .count()
            )

            tna_comp_perc = (
                round((completed / total_act) * 100, 2)
                if total_act > 0 else 0
            )
           
         

            response_data.append({
            "cbr_id": cbr.id,
            "style_image_url": cbr.cbr_img_url,
            "cbr_no": f"{cbr.style} / {cbr.cbr_no}",
            "buyer_style_no": cbr.buyer_style_no,
            "merchant": (
                cbr.merchant.name
                if cbr.merchant else ""
            ),
            "buyer": (
                cbr.buyer.name
                if cbr.buyer else ""
            ),
            "mm_name": (
                cbr.mm.name
                if cbr.mm else ""
            ),
            "unit": (
                cbr.cmp.name
                if cbr.cmp else ""
            ),
            "order_qty": cbr.order_qty,
            "ord_rec_date": cbr.ord_rec_date,
            "ex_factory_date": cbr.ex_factory_date,
            "currency": (
                cbr.currency.name
                if cbr.currency else ""
            ),

            "total_activity": plan["total_activity"],
            "total_deviation": plan["total_deviation"] or 0,
            "total_act": total_act,
            "completed": completed,
            "tna_comp_perc": tna_comp_perc,
            "width": f"width:{tna_comp_perc}%",
          
        })

        return api_response(
            'false',
            total_count,
            'success',
            '',
            {
                "data": response_data,
                "total": total_count,
                "summary": summary,
                "summary1": summary1,
                "all_buyer_order_details": all_buyer_order_details,
                "all_order_details": all_order_details,
                "all_tand_pending_order": all_tand_pending_order,
                  # PCD Status
                "pcd_status": {
                    "meet": meet,
                    "delayed": delayed,
                    "pending": pending,
                    "meet_percent": meet_percent,
                    "delayed_percent": delayed_percent,
                    "pending_percent": pending_percent,
                    "total": total
                }
            },
            '',
            200
        )

class GetOrderProgressTandAData(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")

        if not cbr_id:
            return api_response(
                'false', 0, 'error',
                'CBR ID is required',
                '', '', 400
            )

        try:

            cbr = (
                CbrEntry.objects
                .select_related(
                    'mm',
                    'buyer',
                    'merchant',
                    'style',
                    'currency',
                    'buyer_style'
                )
                .get(
                    id=cbr_id,
                    tenant_id=tenant_id
                )
            )

            total_act = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr_id,
                    activity__type='pre_production'
                )
                .count()
            )

            completed = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr_id,
                    activity__type='pre_production',
                    completed=1
                )
                .count()
            )

            tna_comp_perc = (
                round((completed / total_act) * 100, 2)
                if total_act > 0 else 0
            )

            # -----------------------
            # Header Data
            # -----------------------

            response_data = {
                "mm_name": cbr.mm.name if cbr.mm else "",
                "buyer": cbr.buyer.name if cbr.buyer else "",
                "merchant": cbr.merchant.name if cbr.merchant else "",
                "style": str(cbr.style) if cbr.style else "",
                "currency": cbr.currency.name if cbr.currency else "",
                "buyer_style_no": (
                    cbr.buyer_style.name
                    if cbr.buyer_style else ""
                ),
                "cbr_no": cbr.cbr_no,
                "style_image_url": cbr.cbr_img_url,
                "ex_factory_date": cbr.revised_ex_factory_date
                if cbr.revised_ex_factory_date
                else cbr.ex_factory_date,
                "ord_rec_date": cbr.ord_rec_date,
                "order_qty": cbr.order_qty,
                "price": cbr.price,
                "tna_comp_perc":tna_comp_perc,
            }

            # -----------------------
            # Activity Details
            # -----------------------

            activity_list = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr_id,
                    activity__type='pre_production'
                )
                .select_related(
                    'activity',
                    'user',
                    'color'
                )
                .annotate(
                    title=F('activity__name'),
                    user_name=F('user__first_name')
                )
                .order_by('id')
            )

            total_activity_det = []

            for act in activity_list:

                title = act.title

                if act.color_id:
                    title = (
                        f"{title}-{act.color.name}"
                    )

                if act.reject_cnt and act.reject_cnt > 0:
                    title = (
                        f"{title}-{act.reject_cnt}"
                    )

                total_activity_det.append({
                    "id": act.id,
                    "activity_id": act.activity_id,
                    "title": title,
                    "user": act.user_name,
                    "plan_st_date": act.plan_st_date,
                    "plan_end_date": act.plan_end_date,
                    "act_st_date": act.act_st_date,
                    "act_end_date": act.act_end_date,           
                    "reject_cnt": act.reject_cnt,
                    "color_id": act.color_id,
                    "deviation": act.act_deviation,
                    "total_deviation": act.total_deviation,
                    "status": act.order_status,
                    "status_css": get_color_css(act.order_status)
           
                })

            response_data["total_activity_det"] = total_activity_det          
         

            return api_response(
                'false',
                len(total_activity_det),
                '',
                '',
                response_data,
                '',
                200
            )

        except CbrEntry.DoesNotExist:

            return api_response(
                'false',
                0,
                'error',
                'CBR not found',
                '',
                '',
                404
            )
        

class SaveOrderProgressMom(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error
        
        user_id, error = self.get_current_user(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")
        notes = request.data.get("notes")
        mom_type = request.data.get("type", "production")

        if not cbr_id:
            return api_response(
                'false', 0, 'error',
                'CBR ID is required',
                '', '', 400
            )

        if not notes:
            return api_response(
                'false', 0, 'error',
                'Notes are required',
                '', '', 400
            )

        try:

            cbr = CbrEntry.objects.get(
                id=cbr_id,
                tenant_id=tenant_id,              
            )

            # user = request.user

            PlOrderProgressMom.objects.create(
                date=timezone.now().date(),            
                cbr=cbr,
                type=mom_type,
                notes=notes,
                created_time=timezone.now(),
                updated_time=timezone.now(),
                created_by='',
                updated_by='',
                tenant_id=tenant_id,
                user_id = user_id,
            )

            return api_response(
                'true',
                1,
                'success',
                'MOM saved successfully',
                '',
                '',
                200
            )

        except CbrEntry.DoesNotExist:

            return api_response(
                'false',
                0,
                'error',
                'CBR not found',
                '',
                '',
                404
            )
        
class GetOrderProgressMom(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")

        if not cbr_id:
            return api_response(
                'false',
                0,
                'error',
                'CBR ID is required',
                '',
                '',
                400
            )

        mom_list = (
            PlOrderProgressMom.objects
            .filter(
                tenant_id=tenant_id,
                cbr_id=cbr_id,
                type= 'tanda',
            )
            .select_related('user')
            .annotate(
                user_name=F('user__first_name')
            )
            .order_by('-date', '-id')
        )

        data = []

        for mom in mom_list:

            data.append({
                "id": mom.id,
                "date": mom.date,
                "user_name": mom.user_name,
                "type": mom.type,
                "notes": mom.notes,
                "created_time": mom.created_time
            })

        return api_response(
            'true',
            len(data),
            '',
            '',
            data,
            '',
            200
        )
class GetOrderProgressMomMMWiseDelay(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")

        if not cbr_id:
            return api_response(
                'false',
                0,
                'error',
                'CBR ID is required',
                '',
                '',
                400
            )

        mom_list = (
            PlOrderProgressMom.objects
            .filter(
                tenant_id=tenant_id,
                cbr_id=cbr_id,
                type= 'mm_delay_report',
            )
            .select_related('user')
            .annotate(
                user_name=F('user__first_name')
            )
            .order_by('-date', '-id')
        )

        data = []

        for mom in mom_list:

            data.append({
                "id": mom.id,
                "date": mom.date,
                "user_name": mom.user_name,
                "type": mom.type,
                "notes": mom.notes,
                "created_time": mom.created_time
            })

        return api_response(
            'true',
            len(data),
            '',
            '',
            data,
            '',
            200
        )
    
class GetOrderProgressMomAll(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")

        if not cbr_id:
            return api_response(
                'false',
                0,
                'error',
                'CBR ID is required',
                '',
                '',
                400
            )

        mom_list = (
            PlOrderProgressMom.objects
            .filter(
                tenant_id=tenant_id,
                cbr_id=cbr_id
            )
            .select_related('user')
            .annotate(
                user_name=F('user__first_name')
            )
            .order_by('-date', '-id')
        )

        data = []

        for mom in mom_list:

            data.append({
                "id": mom.id,
                "date": mom.date,
                "user_name": mom.user_name,
                "type": mom.type,
                "notes": mom.notes,
                "created_time": mom.created_time
            })

        return api_response(
            'true',
            len(data),
            '',
            '',
            data,
            '',
            200
        )
    


class GetMMWiseDelayTandAData(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        cbr_id = request.data.get("cbr_id")

        if not cbr_id:
            return api_response(
                'false', 0, 'error',
                'CBR ID is required',
                '', '', 400
            )

        try:

            cbr = (
                CbrEntry.objects
                .select_related(
                    'mm',
                    'buyer',
                    'merchant',
                    'style',
                    'currency',
                    'buyer_style'
                )
                .get(
                    id=cbr_id,
                    tenant_id=tenant_id
                )
            )

            total_act = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr_id,
                    activity__type='pre_production',                    
                )
                .count()
            )

            completed = (
                PlanUserDet.objects
                .filter(
                    tenant_id=tenant_id,
                    cbr_id=cbr_id,
                    activity__type='pre_production',
                    completed=1
                )
                .count()
            )

            tna_comp_perc = (
                round((completed / total_act) * 100, 2)
                if total_act > 0 else 0
            )

            # -----------------------
            # Header Data
            # -----------------------

            response_data = {
                "mm_name": cbr.mm.name if cbr.mm else "",
                "buyer": cbr.buyer.name if cbr.buyer else "",
                "merchant": cbr.merchant.name if cbr.merchant else "",
                "style": str(cbr.style) if cbr.style else "",
                "currency": cbr.currency.name if cbr.currency else "",
                "buyer_style_no": (
                    cbr.buyer_style.name
                    if cbr.buyer_style else ""
                ),
                "cbr_no": cbr.cbr_no,
                "style_image_url": cbr.cbr_img_url,
                "ex_factory_date": cbr.revised_ex_factory_date
                if cbr.revised_ex_factory_date
                else cbr.ex_factory_date,
                "ord_rec_date": cbr.ord_rec_date,
                "order_qty": cbr.order_qty,
                "price": cbr.price,
                "tna_comp_perc":tna_comp_perc,
            }

            # -----------------------
            # Activity Details
            # -----------------------

            activity_list = (
            PlanUserDet.objects
            .filter(
                tenant_id=tenant_id,
                cbr_id=cbr_id,
                activity__type='pre_production',
                order_deviation__gte=7
            )
            .select_related(
                'activity',
                'user',
                'color'
            )
            .annotate(
                title=F('activity__name'),
                user_name=F('user__first_name')
            )
            .order_by('id')
            )

            total_activity_det = []

            for act in activity_list:

                title = act.title

                if act.color_id:
                    title = (
                        f"{title}-{act.color.name}"
                    )

                if act.reject_cnt and act.reject_cnt > 0:
                    title = (
                        f"{title}-{act.reject_cnt}"
                    )

                total_activity_det.append({
                    "id": act.id,
                    "activity_id": act.activity_id,
                    "title": title,
                    "user": act.user_name,
                    "plan_st_date": act.plan_st_date,
                    "plan_end_date": act.plan_end_date,
                    "act_st_date": act.act_st_date,
                    "act_end_date": act.act_end_date,           
                    "reject_cnt": act.reject_cnt,
                    "color_id": act.color_id,
                    "deviation": act.act_deviation,
                    "total_deviation": act.total_deviation,
                    "status": act.order_status,
                    "status_css": get_color_css(act.order_status)
           
                })

            response_data["total_activity_det"] = total_activity_det          
         

            return api_response(
                'false',
                len(total_activity_det),
                '',
                '',
                response_data,
                '',
                200
            )

        except CbrEntry.DoesNotExist:

            return api_response(
                'false',
                0,
                'error',
                'CBR not found',
                '',
                '',
                404
            )


from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework.response import Response

class DelayDashboardAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        live_status = request.data.get('status', '')
        delay_for = request.data.get('delay_for', 'order')
        delay_chart_for = request.data.get('delayChartfor', 'order')

        send_data = {}

        product_config = PlProductConfigModel.objects.filter(
            tenant_id=tenant_id
        ).first()

        fho_activity_ids = []

        if product_config and product_config.fho_activity_id:
            fho_activity_ids = [
                int(x.strip())
                for x in str(product_config.fho_activity_id).split(',')
                if x.strip()
            ]

        status_field = 'order_status'

        queryset = PlanUserDet.objects.filter(
            tenant_id=tenant_id
        )

        if live_status == 'live':
            queryset = queryset.filter(completed=0)

        if delay_for == 'activity':
            status_field = 'status'

        # --------------------------------------------------
        # Status Wise Data
        # --------------------------------------------------

        total_count = queryset.exclude(
            **{status_field: ''}
        ).count()

        status_wise_data = []

        status_mapping = {
            'OnTime Completed': [
                'OnTime Completed'
            ],
            'OnTime': ['Today', 'Upcoming', 'OnTime'],
              'Delay Completed': [
                'Delay Completed',
                'Over Delay Completed'
            ],
            'Delay': ['Delay', 'Over Delay'],         
           
        }

        for category, statuses in status_mapping.items():

            cnt = queryset.filter(
                **{f'{status_field}__in': statuses}
            ).count()

            status_wise_data.append({
                'category': category,
                'count': cnt,
                'percentage': round(
                    (cnt / total_count) * 100,
                    2
                ) if total_count else 0
            })

        send_data['status_wise_data'] = status_wise_data

        # --------------------------------------------------
        # Department Wise
        # --------------------------------------------------

        dept_wise = []

        if product_config:

            dept_mapping = {
                'MM': str(product_config.mm_dept_activity or ''),
                'Sampling': str(product_config.sampling_dept_activity or ''),
                'Pattern': str(product_config.pattern_dept_activity or ''),
                'Fabric': str(product_config.fabric_dept_activity or '')
            }

            users = PlUserConfigModel.objects.filter(
                tenant_id=tenant_id
            ).only(
                'user_id',
                'res_ids'
            )

            for dept_name, responsibility_ids in dept_mapping.items():

                if not responsibility_ids:
                    continue

                dept_resp_ids = [
                    x.strip()
                    for x in responsibility_ids.split(',')
                    if x.strip()
                ]

                user_ids = []

                for user in users:

                    if not user.res_ids:
                        continue

                    user_resp_ids = [
                        x.strip()
                        for x in str(user.res_ids).split(',')
                        if x.strip()
                    ]

                    if any(
                        r in user_resp_ids
                        for r in dept_resp_ids
                    ):
                        user_ids.append(user.user_id)

                dept_queryset = queryset.filter(
                    user_id__in=user_ids
                )

                total = dept_queryset.count()

                delay = dept_queryset.filter(
                    **{
                        f'{status_field}__in': [
                            'Delay',
                            'Over Delay'
                        ]
                    }
                ).count()

                dept_wise.append({
                    'name': dept_name,
                    'user_ids': ','.join(
                        map(str, user_ids)
                    ),
                    'total': total,
                    'Delay': delay,
                    'Delay_perc': round(
                        (delay / total) * 100,
                        2
                    ) if total else 0
                })

        send_data['dept_wise'] = dept_wise
        # --------------------------------------------------
        # Status Wise Delay
        # --------------------------------------------------

        preprod_queryset = queryset.filter(
            completed=0,
            activity_id__in=fho_activity_ids
        )

        send_data['status_wise_delay'] = {
            'Delay': preprod_queryset.filter(
                **{status_field: 'Delay'}
            ).count(),

            'OverDelay': preprod_queryset.filter(
                **{status_field: 'Over Delay'}
            ).count(),

            'upcoming': preprod_queryset.filter(
                **{status_field: 'Upcoming'}
            ).count()
        }

        # --------------------------------------------------
        # Assignee List
        # --------------------------------------------------

        assignee_list = list(
            preprod_queryset.filter(
                **{
                    f'{status_field}__in': [
                        'Delay',
                        'Over Delay',
                        'Upcoming'
                    ]
                }
            )
            .values(
                'user_id',
                'user__first_name'
            )
            .annotate(
                tasks=Count('id')
            )
            .order_by('user__first_name')
        )

        send_data['assignee_list'] = assignee_list

        send_data['assignee_wise_tasks'] = {
            'labels': [
                row['user__first_name']
                for row in assignee_list
            ],
            'series': [
                row['tasks']
                for row in assignee_list
            ]
        }

        # --------------------------------------------------
        # Activity List
        # --------------------------------------------------

        tasks_list = list(
            preprod_queryset.filter(
                **{
                    f'{status_field}__in': [
                        'Delay',
                        'Over Delay',
                        'Upcoming'
                    ]
                }
            )
            .values(
                'activity_id',
                'activity__name'
            )
            .annotate(
                tasks=Count('id')
            )
            .order_by('activity__name')
        )

        send_data['tasks_list'] = tasks_list

        # --------------------------------------------------
        # Status List
        # --------------------------------------------------

        send_data['status_list'] = [
            {
                'status': 'Upcoming',
                'id': 'upcoming'
            },
            {
                'status': 'Delay',
                'id': 'Delay'
            },
            {
                'status': 'Over Delay',
                'id': 'Over Delay'
            }
        ]


        send_data['bar_chart_labels'] = []
        send_data['total'] = []
        send_data['Delay'] = []
        send_data['Delay_perc'] = []

        for row in dept_wise:

            send_data['bar_chart_labels'].append(
                row['name']
            )

            send_data['total'].append(
                row['total']
            )

            send_data['Delay'].append(
                row['Delay']
            )

            send_data['Delay_perc'].append(
                row['Delay_perc']
            )

        return Response({
            'status': True,
            'data': send_data
        })


from django.db.models import Q, F
from rest_framework.views import APIView

class ListDelayActivityStatusAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        user_id = request.user.user_id

        selected_activity_id = request.data.get(
            'selectedActivityId'
        )

        selected_assigned_person_id = request.data.get(
            'selectedAssignedPersonId'
        )

        selected_status = request.data.get(
            'selectedStatus'
        )

        filters = Q(
            tenant_id=tenant_id,
            completed=0,
            activity__type='pre_production',
            order_status__in=[
                'Delay',
                'Over Delay',
                'Upcoming'
            ]
        )
    

        if selected_activity_id not in [
            None, '', 'undefined'
        ]:
            filters &= Q(
                activity_id=selected_activity_id
            )

        if selected_assigned_person_id not in [
            None, '', 'undefined', 'null'
        ]:
            filters &= Q(
                user_id=selected_assigned_person_id
            )

        if selected_status not in [
            None, '', 'undefined', 'null'
        ]:
            filters &= Q(
                order_status=selected_status
            )

        # --------------------------------------------------
        # Reporting hierarchy
        # --------------------------------------------------

        is_admin = getattr(
            request.user,
            'is_admin',
            False
        )

        if not is_admin:

            reporting_users = list(
                User.objects.filter(
                    reporting_to__contains=str(user_id)
                ).values_list(
                    'id',
                    flat=True
                )
            )

            reporting_users.append(user_id)

            filters &= Q(
                user_id__in=reporting_users
            )

        data = (
            PlanUserDet.objects
            .filter(filters)
            .select_related(
                'activity',
                'user',
                'color',
                'cbr',
                'cbr__buyer',
                'cbr__style'
            )
            .order_by('-id')
        )

        response_data = []

        for row in data:

            activity_name = (
                row.activity.name
                if row.activity
                else ''
            )

            if row.color_id:
                activity_name = (
                    f"{activity_name}-{row.color.name}"
                )

            response_data.append({
                "id": row.id,
                "cbr_id": row.cbr_id,

                "cbr_no": (
                    f"{row.cbr.style} / "
                    f"{row.cbr.cbr_no}"
                    if row.cbr
                    else ""
                ),

                "buyer_style_no": (
                    row.cbr.buyer_style_no
                    if row.cbr
                    else ""
                ),

                "buyer": (
                    row.cbr.buyer.name
                    if row.cbr and row.cbr.buyer
                    else ""
                ),

                "activity_id": row.activity_id,

                "activity_name": activity_name,

                "user_id": row.user_id,

                "user": (
                    row.user.first_name
                    if row.user
                    else ""
                ),

                "plan_st_date": row.plan_st_date,
                "plan_end_date": row.plan_end_date,
                "act_st_date": row.act_st_date,
                "act_end_date": row.act_end_date,

                "deviation": row.order_deviation,

                "status": row.order_status,

                "completed": row.completed,

                "color_id": row.color_id
            })

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )
    
from django.db.models import Count, Q, Case, When, IntegerField, Sum
from rest_framework.views import APIView

class GetMMDelayListAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        user_ids = request.data.get('user_ids', '')
        name = request.data.get('name', '')
        live_status = request.data.get('status', '')
        delay_for = request.data.get('delay_for', 'order')
        delay_chart_for = request.data.get('delayChartfor', 'order')

        status_field = 'order_status'

        if delay_for == 'activity':
            status_field = 'status'

        # ==================================================
        # ORDER BASED
        # ==================================================

        if delay_chart_for == 'order':

            filters = Q(
                tenant_id=tenant_id
            ) 

            if live_status == 'live':
                filters &= Q(completed=0)

            if user_ids:

                user_id_list = [
                    int(x)
                    for x in str(user_ids).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_id_list
                )

            queryset = PlanUserDet.objects.filter(filters)

            # ------------------------------------------
            # Fabric / Pattern -> Group By User
            # ------------------------------------------

            if name in ['Fabric', 'Pattern']:

                styles_list = (
                    queryset
                    .values(
                        'user_id',
                        'user__first_name'
                    )
                    .annotate(
                        total_count=Count('id'),
                        Delay=Sum(
                            Case(
                                When(
                                    **{
                                        f'{status_field}__in': [
                                            'Delay',
                                            'Over Delay'
                                        ]
                                    },
                                    then=1
                                ),
                                default=0,
                                output_field=IntegerField()
                            )
                        )
                    )
                    .order_by(
                        'user__first_name'
                    )
                )

                response_data = []

                for row in styles_list:

                    response_data.append({
                        "user_id": row['user_id'],
                        "mm": row['user__first_name'],
                        "total_count": row['total_count'],
                        "Delay": row['Delay'] or 0
                    })

            # ------------------------------------------
            # Other Dept -> Group By MM
            # ------------------------------------------

            else:

                styles_list = (
                    queryset
                    .values(
                        'cbr__mm_id',
                        'cbr__mm__name'
                    )
                    .annotate(
                        total_count=Count('id'),
                        Delay=Sum(
                            Case(
                                When(
                                    **{
                                        f'{status_field}__in': [
                                            'Delay',
                                            'Over Delay'
                                        ]
                                    },
                                    then=1
                                ),
                                default=0,
                                output_field=IntegerField()
                            )
                        )
                    )
                    .order_by(
                        'cbr__mm__name'
                    )
                )

                response_data = []

                for row in styles_list:

                    response_data.append({
                        "mm_id": row['cbr__mm_id'],
                        "mm": row['cbr__mm__name'],
                        "user_id": user_ids,
                        "total_count": row['total_count'],
                        "Delay": row['Delay'] or 0
                    })

        # ==================================================
        # ACTIVITY BASED (Instant Tasks)
        # ==================================================

        else:

            status_field = 'status'

            filters = Q(
                tenant_id=tenant_id
            )

            if live_status == 'live':
                filters &= Q(completed=0)

            if user_ids:

                user_id_list = [
                    int(x)
                    for x in str(user_ids).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_id_list
                )

            queryset = PlUserInstantDetModel.objects.filter(
                filters
            )

            if name in ['Fabric', 'Pattern']:

                styles_list = (
                    queryset
                    .values(
                        'user_id',
                        'user__first_name'
                    )
                    .annotate(
                        total_count=Count('id'),
                        Delay=Sum(
                            Case(
                                When(
                                    status__in=[
                                        'Delay',
                                        'Over Delay'
                                    ],
                                    then=1
                                ),
                                default=0,
                                output_field=IntegerField()
                            )
                        )
                    )
                    .order_by(
                        'user__first_name'
                    )
                )

                response_data = []

                for row in styles_list:

                    response_data.append({
                        "user_id": row['user_id'],
                        "mm": row['user__first_name'],
                        "total_count": row['total_count'],
                        "Delay": row['Delay'] or 0
                    })

            else:

                styles_list = (
                    queryset
                    .values(
                        'instant_mas__assignee_user__reporting_to'
                    )
                    .annotate(
                        total_count=Count('id'),
                        Delay=Sum(
                            Case(
                                When(
                                    status__in=[
                                        'Delay',
                                        'Over Delay'
                                    ],
                                    then=1
                                ),
                                default=0,
                                output_field=IntegerField()
                            )
                        )
                    )
                )

                response_data = []

                for row in styles_list:

                    mm = MarketingManagerMas.objects.filter(
                        user_id=row[
                            'instant_mas__assignee_user__reporting_to'
                        ]
                    ).first()

                    response_data.append({
                        "mm_id": mm.id if mm else 0,
                        "mm": mm.name if mm else '',
                        "user_id": user_ids,
                        "total_count": row['total_count'],
                        "Delay": row['Delay'] or 0
                    })

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )
    
from django.db.models import Count, Sum, Case, When, IntegerField, Q
from rest_framework.views import APIView

class GetMerchantDelayListAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        user_id = request.data.get('user_id', '')
        mm_id = request.data.get('mm_id', '')
        live_status = request.data.get('status', '')
        delay_for = request.data.get('delay_for', 'order')
        delay_chart_for = request.data.get('delayChartfor', 'order')

        status_field = 'order_status'

        if delay_for == 'activity':
            status_field = 'status'

        # =====================================================
        # ORDER BASED
        # =====================================================

        if delay_chart_for == 'order':

            filters = Q(
                tenant_id=tenant_id
            ) 

            if live_status == 'live':
                filters &= Q(completed=0)

            if user_id:

                user_ids = [
                    int(x)
                    for x in str(user_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_ids
                )

            if mm_id not in ['', None, 'null']:

                mm_ids = [
                    int(x)
                    for x in str(mm_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    cbr__mm_id__in=mm_ids
                )

            queryset = PlanUserDet.objects.filter(
                filters
            )

            styles_list = (
                queryset
                .values(
                    'cbr__merchant_id',
                    'cbr__mm_id'
                )
                .annotate(
                    total_count=Count('id'),

                    Delay=Sum(
                        Case(
                            When(
                                **{
                                    f'{status_field}__in': [
                                        'Delay',
                                        'Over Delay'
                                    ]
                                },
                                then=1
                            ),
                            default=0,
                            output_field=IntegerField()
                        )
                    )
                )
                .order_by(
                    'cbr__merchant_id'
                )
            )

            response_data = []

            for row in styles_list:

                merchant_name = ''

                if row['cbr__merchant_id']:

                    merchant = MerchantMas.objects.filter(
                        id=row['cbr__merchant_id']
                    ).first()

                    merchant_name = (
                        merchant.name
                        if merchant else ''
                    )

                response_data.append({
                    "merchant_id": row['cbr__merchant_id'],
                    "mm_id": row['cbr__mm_id'],
                    "merchant": merchant_name,
                    "user_id": user_id,
                    "total_count": row['total_count'],
                    "Delay": row['Delay'] or 0
                })

        # =====================================================
        # ACTIVITY BASED
        # =====================================================

        else:

            filters = Q(
                tenant_id=tenant_id
            )

            if live_status == 'live':
                filters &= Q(completed=0)

            if user_id:

                user_ids = [
                    int(x)
                    for x in str(user_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_ids
                )

            queryset = PlUserInstantDetModel.objects.filter(
                filters
            )

            styles_list = (
                queryset
                .values(
                    'instant_mas__assignee_user_id',
                    'instant_mas__assignee_user__reporting_to'
                )
                .annotate(
                    total_count=Count('id'),

                    Delay=Sum(
                        Case(
                            When(
                                status__in=[
                                    'Delay',
                                    'Over Delay'
                                ],
                                then=1
                            ),
                            default=0,
                            output_field=IntegerField()
                        )
                    )
                )
            )

            response_data = []

            for row in styles_list:

                assignee_user_id = row[
                    'instant_mas__assignee_user_id'
                ]

                reporting_to = row[
                    'instant_mas__assignee_user__reporting_to'
                ]

                if mm_id not in ['', None, 'null']:

                    mm = MarketingManagerMas.objects.filter(
                        id__in=[
                            int(x)
                            for x in str(mm_id).split(',')
                            if x.strip()
                        ],
                        user_id=reporting_to
                    ).first()

                    if not mm:
                        continue

                merchant = MerchantMas.objects.filter(
                    user_id=assignee_user_id
                ).first()

                mm = MarketingManagerMas.objects.filter(
                    user_id=reporting_to
                ).first()

                response_data.append({
                    "merchant_id": assignee_user_id,
                    "mm_id": mm.id if mm else 0,
                    "merchant": (
                        merchant.name
                        if merchant else ''
                    ),
                    "user_id": user_id,
                    "total_count": row['total_count'],
                    "Delay": row['Delay'] or 0
                })

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )
    

from django.db.models import Count, Sum, Case, When, IntegerField, Q
from rest_framework.views import APIView

class GetBuyerDelayListAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        user_id = request.data.get('user_id', '')
        mm_id = request.data.get('mm_id', '')
        merchant_id = request.data.get('merchant_id', '')
        live_status = request.data.get('status', '')
        delay_for = request.data.get('delay_for', 'order')
        delay_chart_for = request.data.get('delayChartfor', 'order')

        status_field = 'order_status'

        if delay_for == 'activity':
            status_field = 'status'

        # =====================================================
        # ORDER BASED
        # =====================================================

        if delay_chart_for == 'order':

            filters = Q(
                tenant_id=tenant_id
            ) 
            if live_status == 'live':
                filters &= Q(completed=0)

            if user_id:

                user_ids = [
                    int(x)
                    for x in str(user_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_ids
                )

            if mm_id:

                mm_ids = [
                    int(x)
                    for x in str(mm_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    cbr__mm_id__in=mm_ids
                )

            if merchant_id:

                merchant_ids = [
                    int(x)
                    for x in str(merchant_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    cbr__merchant_id__in=merchant_ids
                )

            queryset = PlanUserDet.objects.filter(
                filters
            )

            styles_list = (
                queryset
                .values(
                    'cbr__buyer_id',
                    'cbr__merchant_id',
                    'cbr__mm_id'
                )
                .annotate(
                    total_count=Count('id'),

                    Delay=Sum(
                        Case(
                            When(
                                **{
                                    f'{status_field}__in': [
                                        'Delay',
                                        'Over Delay'
                                    ]
                                },
                                then=1
                            ),
                            default=0,
                            output_field=IntegerField()
                        )
                    )
                )
                .order_by(
                    'cbr__buyer_id'
                )
            )

            response_data = []

            for row in styles_list:

                buyer_name = ''

                if row['cbr__buyer_id']:

                    buyer = BuyerMas.objects.filter(
                        id=row['cbr__buyer_id']
                    ).first()

                    buyer_name = (
                        buyer.name
                        if buyer else ''
                    )

                response_data.append({
                    "buyer_id": row['cbr__buyer_id'],
                    "merchant_id": row['cbr__merchant_id'],
                    "mm_id": row['cbr__mm_id'],
                    "buyer": buyer_name,
                    "user_id": user_id,
                    "total_count": row['total_count'],
                    "Delay": row['Delay'] or 0
                })

        # =====================================================
        # ACTIVITY BASED
        # =====================================================

        else:

            filters = Q(
                tenant_id=tenant_id
            )

            if live_status == 'live':
                filters &= Q(completed=0)

            if user_id:

                user_ids = [
                    int(x)
                    for x in str(user_id).split(',')
                    if x.strip()
                ]

                filters &= Q(
                    user_id__in=user_ids
                )

            queryset = PlUserInstantDetModel.objects.filter(
                filters
            )

            styles_list = (
                queryset
                .values(
                    'instant_mas__buyer_id',
                    'instant_mas__assignee_user_id',
                    'instant_mas__assignee_user__reporting_to'
                )
                .annotate(
                    total_count=Count('id'),

                    Delay=Sum(
                        Case(
                            When(
                                status__in=[
                                    'Delay',
                                    'Over Delay'
                                ],
                                then=1
                            ),
                            default=0,
                            output_field=IntegerField()
                        )
                    )
                )
            )

            response_data = []

            for row in styles_list:

                buyer_id_val = row[
                    'instant_mas__buyer_id'
                ]

                assignee_user_id = row[
                    'instant_mas__assignee_user_id'
                ]

                reporting_to = row[
                    'instant_mas__assignee_user__reporting_to'
                ]

                mm = MarketingManagerMas.objects.filter(
                    user_id=reporting_to
                ).first()

                merchant = MerchantMas.objects.filter(
                    user_id=assignee_user_id
                ).first()

                # MM Filter
                if mm_id:

                    mm_ids = [
                        int(x)
                        for x in str(mm_id).split(',')
                        if x.strip()
                    ]

                    if not mm or mm.id not in mm_ids:
                        continue

                # Merchant Filter
                if merchant_id:

                    merchant_ids = [
                        int(x)
                        for x in str(merchant_id).split(',')
                        if x.strip()
                    ]

                    if not merchant or merchant.id not in merchant_ids:
                        continue

                buyer_name = ''

                if buyer_id_val:

                    buyer = BuyerMas.objects.filter(
                        id=buyer_id_val
                    ).first()

                    buyer_name = (
                        buyer.name
                        if buyer else ''
                    )

                response_data.append({
                    "buyer_id": buyer_id_val,
                    "merchant_id": merchant.id if merchant else 0,
                    "mm_id": mm.id if mm else 0,
                    "buyer": buyer_name,
                    "user_id": user_id,
                    "total_count": row['total_count'],
                    "Delay": row['Delay'] or 0
                })

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )
    
from django.db.models import Q
from rest_framework.views import APIView

class GetStyleDelayListAPIView(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        user_id = request.data.get('user_id', '')
        mm_id = request.data.get('mm_id', '')
        merchant_id = request.data.get('merchant_id', '')
        buyer_id = request.data.get('buyer_id', '')
        live_status = request.data.get('status', '')
        delay_for = request.data.get('delay_for', 'order')
        delay_chart_for = request.data.get('delayChartfor', 'order')

        # =====================================================
        # ORDER BASED
        # =====================================================

        if delay_chart_for == 'order':

            status_field = 'order_status'

            if delay_for == 'activity':
                status_field = 'status'

            filters = Q(
                tenant_id=tenant_id
            ) 

            if live_status == 'live':
                filters &= Q(completed=0)

            filters &= Q(
                **{
                    f'{status_field}__in': [
                        'Delay',
                        'Over Delay'
                    ]
                }
            )

            if user_id:
                filters &= Q(
                    user_id__in=[
                        int(x)
                        for x in str(user_id).split(',')
                        if x.strip()
                    ]
                )

            if mm_id:
                filters &= Q(
                    cbr__mm_id__in=[
                        int(x)
                        for x in str(mm_id).split(',')
                        if x.strip()
                    ]
                )

            if merchant_id:
                filters &= Q(
                    cbr__merchant_id__in=[
                        int(x)
                        for x in str(merchant_id).split(',')
                        if x.strip()
                    ]
                )

            if buyer_id:
                filters &= Q(
                    cbr__buyer_id__in=[
                        int(x)
                        for x in str(buyer_id).split(',')
                        if x.strip()
                    ]
                )

            styles_list = (
                PlanUserDet.objects
                .filter(filters)
                .select_related(
                    'user',
                    'activity',
                    'color',
                    'cbr',
                    'cbr__buyer',
                    'cbr__style'
                )
                .order_by(status_field)
            )

            response_data = []

            for row in styles_list:

                activity_name = (
                    row.activity.name
                    if row.activity else ''
                )

                if row.color_id:

                    color_name = (
                        row.color.name
                        if row.color else ''
                    )

                    activity_name = (
                        f"{activity_name}-{color_name}"
                    )

                if row.reject_cnt and row.reject_cnt > 0:
                    activity_name = (
                        f"{activity_name}-/ REP"
                    )

                response_data.append({
                    "id": row.id,
                    "cbr_id": row.cbr_id,

                    "user_id": row.user_id,
                    "user": (
                        row.user.first_name
                        if row.user else ''
                    ),

                    "cbr_no": (
                        f"{row.cbr.style} / "
                        f"{row.cbr.cbr_no}"
                        if row.cbr else ''
                    ),

                    "buyer_style_no": (
                        row.cbr.buyer_style_no
                        if row.cbr else ''
                    ),

                    "buyer": (
                        row.cbr.buyer.name
                        if row.cbr and row.cbr.buyer
                        else ''
                    ),

                    "activity_id": row.activity_id,
                    "activity_name": activity_name,

                    "color_id": row.color_id,
                    "reject_cnt": row.reject_cnt,

                    "plan_st_date": row.plan_st_date,
                    "plan_end_date": row.plan_end_date,
                    "act_st_date": row.act_st_date,
                    "act_end_date": row.act_end_date,

                    "deviation": row.order_deviation,

                    "status": getattr(
                        row,
                        status_field
                    ),

                    "order_status": row.order_status
                })

        # =====================================================
        # ACTIVITY BASED
        # =====================================================

        else:

            filters = Q(
                tenant_id=tenant_id
            )

            if live_status == 'live':
                filters &= Q(completed=0)

            filters &= Q(
                status__in=[
                    'Delay',
                    'Over Delay'
                ]
            )

            if user_id:
                filters &= Q(
                    user_id__in=[
                        int(x)
                        for x in str(user_id).split(',')
                        if x.strip()
                    ]
                )

            styles_list = (
                PlUserInstantDetModel.objects
                .filter(filters)
                .select_related(
                    'instant_mas',
                    'user'
                )
                .order_by('status')
            )

            response_data = []

            for row in styles_list:

                instant_task = row.instant_mas

                reporting_to = None

                if (
                    instant_task and
                    instant_task.assignee_user
                ):
                    reporting_to = (
                        instant_task
                        .assignee_user
                        .reporting_to
                    )

                mm = None

                if reporting_to:
                    mm = (
                        MarketingManagerMas.objects
                        .filter(
                            user_id=reporting_to
                        )
                        .first()
                    )

                merchant = None

                if (
                    instant_task and
                    instant_task.assignee_user_id
                ):
                    merchant = (
                        MerchantMas.objects
                        .filter(
                            user_id=instant_task.assignee_user_id
                        )
                        .first()
                    )

                # MM Filter

                if mm_id:

                    mm_ids = [
                        int(x)
                        for x in str(mm_id).split(',')
                        if x.strip()
                    ]

                    if not mm or mm.id not in mm_ids:
                        continue

                # Merchant Filter

                if merchant_id:

                    merchant_ids = [
                        int(x)
                        for x in str(merchant_id).split(',')
                        if x.strip()
                    ]

                    if (
                        not merchant or
                        merchant.id not in merchant_ids
                    ):
                        continue

                # Buyer Filter

                if buyer_id:

                    buyer_ids = [
                        int(x)
                        for x in str(buyer_id).split(',')
                        if x.strip()
                    ]

                    if (
                        not instant_task or
                        instant_task.buyer_id not in buyer_ids
                    ):
                        continue

                style_name = ''

                if (
                    instant_task and
                    instant_task.instant_style_id
                ):
                    style_obj = (
                        InstantStyleMasModel.objects
                        .filter(
                            id=instant_task.instant_style_id
                        )
                        .first()
                    )

                    style_name = (
                        style_obj.name
                        if style_obj else ''
                    )

                response_data.append({
                    "id": row.id,

                    "user_id": row.user_id,

                    "user": (
                        row.user.first_name
                        if row.user else ''
                    ),

                    "cbr_no": (
                        f"{style_name} / "
                        f"{instant_task.instant_no}"
                        if instant_task else ''
                    ),

                    "buyer_style_no": (
                        instant_task.buyer_style_no
                        if instant_task else ''
                    ),

                    "buyer": (
                        instant_task.buyer.name
                        if (
                            instant_task and
                            instant_task.buyer
                        )
                        else ''
                    ),

                    "activity_name": (
                        instant_task.task_name
                        if instant_task else ''
                    ),

                    "deviation": row.act_deviation,

                    "status": row.status,
                    "order_status": row.status
                })

        return api_response(
            'false',
            len(response_data),
            '',
            '',
            response_data,
            '',
            200
        )