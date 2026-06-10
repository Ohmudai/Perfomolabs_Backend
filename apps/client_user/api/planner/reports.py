from django.db.models import Q
from rest_framework.views import APIView

from core.services.api_response import api_response
from core.mixins.user_mixin import UserMixin

from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.models.Common.activity_mas import ActivityMas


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

        activities = list(
            ActivityMas.objects.filter(
                tenant_id=tenant_id,
                key_activity=True,
                type='pre_production'
            )
            .order_by('id')
        )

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