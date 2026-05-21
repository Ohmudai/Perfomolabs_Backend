from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from apps.client_user.models.planner.pl_sample_cost import PlSamplePcCostEntry
from apps.client_user.models.fabric.order_entry import CbrEntry
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas
from apps.client_user.serializers.planner.pl_sample_cost import PlSamplePcCostEntrySerializer
import json
from django.db.models import Prefetch
from apps.client_user.services.raw_query_service import RawQueryService


class ListCbrEntryForActivityCompletionAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = request.data

        cbr_id         = data.get('cbr_id')
        merchant_id    = data.get('merchant_id')
        buyer_id       = data.get('buyer_id')
        buyer_style_id = data.get('buyer_style_id')     
        completed      = data.get('completed')
        cmp_id         = data.get('cmp_id')
        mm_id          = data.get('mm_id')
        status         = data.get('status')
        limit          = int(data.get('limit', 30))
        offset         = int(data.get('offset', 0))

        qs = (
            CbrEntry.objects
            .select_related('mm', 'merchant', 'buyer', 'buyer_style', 'style', 'style_type',  'currency', 'cmp')
            .prefetch_related(
                Prefetch(
                    'plan_entries',
                    queryset=PlPlanEntryMas.objects.only('cbr_id', 'pre_prod_cmplted'),
                    to_attr='plan_entries_list'
                )
            )
            .filter(tenant_id=tenant_id, completed=0,plan_id__isnull=False)
            .exclude(plan_id=0)
        )

        # Optional filters — skip null/empty string values (mirrors PHP checks)
        if cbr_id and cbr_id != 'null':
            qs = qs.filter(id=cbr_id)
        if merchant_id and merchant_id != 'null':
            qs = qs.filter(merchant_id=merchant_id)
        if buyer_id and buyer_id != 'null':
            qs = qs.filter(buyer_id=buyer_id)
        if buyer_style_id and buyer_style_id != 'null':
            qs = qs.filter(buyer_style_id=buyer_style_id)      
        if completed and completed != 'null':
            qs = qs.filter(completed=completed)
        if cmp_id and cmp_id != 'null':
            qs = qs.filter(cmp_id=cmp_id)
        if mm_id and mm_id != 'null':
            qs = qs.filter(mm_id=mm_id)

        # Status filter maps to plan_entry_mas.pre_prod_cmplted via the LEFT JOIN
        if status and status != 'null':
            if status == '1':
                qs = qs.filter(plan_entries__pre_prod_cmplted=1)
            elif status == '2':
                qs = qs.filter(plan_entries__pre_prod_cmplted=0)

        qs = qs.order_by('-id')

        total_count = qs.count()

        entries = qs[offset: offset + limit]

        result = []
        for entry in entries:
            ex_factory_date = (
                entry.revised_ex_factory_date
                if entry.revised_ex_factory_date and entry.revised_ex_factory_date != '0000-00-00'
                else entry.ex_factory_date
            )

            result.append({
                'id':                       entry.id,
                'cbr_no':                   entry.cbr_no,
                'allocate_type':            entry.allocate_type,
                'type':                     entry.type,
                'party_id':                 entry.party_id,
                'po_type':                  entry.po_type,
                'cmp_id':                   entry.cmp_id,
                'unit_name':                entry.cmp.name if entry.cmp_id else '',
                'mm_id':                    entry.mm_id,
                'marketing_manager':        entry.mm.name if entry.mm_id else '',
                'merchant_id':              entry.merchant_id,
                'merchant':                 entry.merchant.name if entry.merchant_id else '',
                'ord_rec_date':             entry.ord_rec_date,
                'order_entry_date':         entry.order_entry_date,
                'pattern_ref_no':           entry.pattern_ref_no,
                'shipment_via':             entry.shipment_via,
                'buyer_id':                 entry.buyer_id,
                'buyer':                    entry.buyer.name if entry.buyer_id else '',
                'buyer_dept_id':            entry.buyer_dept_id,
                'month':                    entry.month,
                'style_id':                 entry.style_id,
                'style':                    entry.style.name if entry.style_id else '',
                'style_type_id':            entry.style_type_id,
                'style_type':               entry.style_type.name if entry.style_type_id else '',
                'sustain_fab_id':           entry.sustain_fab_id,
                'desc':                     entry.desc,
                'revised_ex_factory_date':  entry.revised_ex_factory_date,
                'ex_factory_date':          ex_factory_date,
                'gray_fabric':              entry.gray_fabric,
                'buyer_style_id':           entry.buyer_style_id,
                'buyer_style_no':           entry.buyer_style.name if entry.buyer_style_id else '',
                'gray_fabric_type_id':      entry.gray_fabric_type_id,
                'approx_sam':               entry.approx_sam,
                'season_id':                entry.season_id,
                'fabric_type_id':           entry.fabric_type_id,
                'emplishment_id':           entry.emplishment_id,
                'no_of_stitch':             entry.no_of_stitch,                    
                'currency_id':              entry.currency_id,
                'currency':                 entry.currency.name if entry.currency_id else '',
                'order_qty':                entry.order_qty,
                'price':                    entry.price,
                'order_value':              entry.order_value,
                'po_qty':                   entry.po_qty,
                'remarks':                  entry.remarks,
                'plan_id':                  entry.plan_id,
                'completed':                entry.completed,
            })

        return api_response('false', 0, 'success', '', {'data': result, 'total': total_count}, '')
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, date):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = (
            PlSamplePcCostEntry.objects
            .filter(
                tenant_id=tenant_id,
                date=date
            )
            .order_by('id')
        )

        serializer = PlSamplePcCostEntrySerializer(
            queryset,
            many=True
        )

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            ''
        )
    
class GetCbrToDoListForResponsibleDataAPI(APIView, UserMixin):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, cbr_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        try:
            entry = (
                CbrEntry.objects
                .select_related('mm', 'merchant', 'buyer', 'buyer_style', 'style', 'currency')
                .get(id=cbr_id, tenant_id=tenant_id)
            )
        except CbrEntry.DoesNotExist:
            return api_response('false', 1, 'error', 'CBR Entry not found', '', '')

        ex_factory_date = (
            entry.revised_ex_factory_date
            if entry.revised_ex_factory_date and entry.revised_ex_factory_date != '0000-00-00'
            else entry.ex_factory_date
        )

        order_lead_time = (
            (ex_factory_date - entry.ord_rec_date).days
            if ex_factory_date and entry.ord_rec_date else None
        )

        cbr_data = {
            'mm_id':            entry.mm_id,
            'mm_name':          entry.mm.name if entry.mm_id else '',
            'merchant_id':      entry.merchant_id,
            'merchant':         entry.merchant.name if entry.merchant_id else '',
            'buyer_id':         entry.buyer_id,
            'buyer':            entry.buyer.name if entry.buyer_id else '',
            'buyer_style_id':   entry.buyer_style_id,
            'buyer_style_no':   entry.buyer_style.name if entry.buyer_style_id else '',
            'style_id':         entry.style_id,
            'style':            entry.style.name if entry.style_id else '',
            'currency_id':      entry.currency_id,
            'currency':         entry.currency.name if entry.currency_id else '',
            'cbr_no':           entry.cbr_no,
            'ord_rec_date':     entry.ord_rec_date,
            'ex_factory_date':  ex_factory_date,
            'order_qty':        entry.order_qty,
            'price':            entry.price,
            'order_value':      entry.order_value,
            'po_qty':           entry.po_qty,
            'cmp_id':           entry.cmp_id,
            'fin_year':         entry.ord_rec_date.year if entry.ord_rec_date else None,
            'order_lead_time':  order_lead_time,
        }

        activity_det = RawQueryService.fetch_all("""
            SELECT
                pud.issue_entry_id,
                pud.completed,
                pud.activity_behavior,
                pud.src_activity_id as src_activity,
                pud.activity_type,
                pud.plan_mas_id,
                pud.id                  AS qr_id,
                pud.cbr_id,
                pud.activity_id,
                pud.plan_st_date,
                pud.plan_end_date,
                pud.act_st_date,
                pud.act_end_date,               
                pud.user_id,
                pud.id,
                pud.reject_cnt,
                pud.color_id,
                pud.act_deviation,
                pud.total_deviation,
                pud.order_status        AS status,
                ta.sequence,
                am.name                 AS title,
                u.username          AS user,
                ped.sequence            AS entry_sequence,
                ped.id                  AS plan_entry_det_id
            FROM pl_plan_user_det pud
            INNER JOIN pl_plan_entry_mas pem  ON pem.id = pud.plan_mas_id
            LEFT JOIN pl_template_activity ta  ON ta.template_mas_id = pem.template_id
                                              AND ta.activity_id = pud.activity_id
            LEFT JOIN activity_mas am          ON am.id = pud.activity_id
            LEFT JOIN pl_plan_entry_det ped    ON ped.plan_mas_id = pem.id
                                              AND ped.activity_id = pud.activity_id
            LEFT JOIN users u              ON u.user_id = pud.user_id
            WHERE pud.cbr_id = %s
              AND am.type = 'pre_production'
            ORDER BY ped.id, ped.sequence ASC
        """, [cbr_id])

        for act in activity_det:
            # Append color name to title if color is set
            if act.get('color_id') and act['color_id'] != 0:
                color = RawQueryService.fetch_one(
                    "SELECT name FROM color_mas WHERE id = %s", [act['color_id']]
                )
                act['color'] = color['name'] if color else ''
                act['title'] = f"{act['title']}-{act['color']}"

            # Append reject count to title if any
            if act.get('reject_cnt') and act['reject_cnt'] > 0:
                act['title'] = f"{act['title']}-{act['reject_cnt']}"

            # Get status CSS from color_mas
            # status_css = RawQueryService.fetch_one(
            #     "SELECT css_class FROM color_mas WHERE status = %s", [act['status']]
            # )
            # act['status_css'] = status_css['css_class'] if status_css else ''
            act['status_css'] =  ''

        cbr_data['total_activity_det'] = activity_det

        return api_response('false', 0, 'success', '', cbr_data, '')