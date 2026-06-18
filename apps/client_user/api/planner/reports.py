from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.db.models import Q, Sum, Max, F
from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin
from apps.client_user.models.fabric.order_entry import CbrEntry
import json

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
                    'updated_by': user.id,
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
        #         Q(cbr__merchant__user_id=user.id) |
        #         Q(cbr__mm__user_id=user.id)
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
            PlanUserDet.objects
            .filter(filters)            
            .values(
                'cbr_id',
                'cbr__merchant_id',
                'cbr__buyer_id',
                'cbr__mm_id',
                'cbr__buyer_style_no'
            )
            .annotate(
                total_activity=Count('id'),
                total_deviation=Sum('order_deviation')
            )
            # .order_by(
            #     data.get("sorting", "cbr__ex_factory_date")
            # )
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
                .get(id=plan['cbr_id'])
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