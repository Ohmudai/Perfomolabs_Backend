from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from apps.client_user.models.planner.pl_template_mas import PlTemplateMas, PlTemplateActivity
from apps.client_user.serializers.planner.pl_template import PlTemplateMasSerializer, PlTemplateActivitySerializer
from apps.client_user.services.raw_query_service import RawQueryService
from apps.client_user.services.instant_task_service import get_product_config
from core.mixins.user_mixin import UserMixin
from core.services.api_response import api_response
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

from apps.client_user.serializers.planner.pl_instant_template import PlInstantTemplateMasSerializer,PlInstantTemplateActivitySerializer
from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateActivity, PlInstantTemplateMas


class PlTemplateMasListAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = PlTemplateMas.objects.filter(
            tenant_id=tenant_id
        ).order_by('id')

        postdata = request.data
        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)
        result_page         = paginator.paginate_queryset(queryset, request)
        serializer          = PlTemplateMasSerializer(result_page, many=True)

        return api_response('false', queryset.count(), '', '', serializer.data, '', 200)


class PlTemplateMasAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['buyer']      = data.get('buyer_id') or data.get('buyer')

        name = data.get('name')
        if PlTemplateMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Template Name Already Exists!', '', '')

        serializer = PlTemplateMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id    = tenant_id,
                created_time = timezone.now(),
                updated_time = timezone.now()
            )
            return api_response('true', 0, 'success', 'Template Saved!', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class PlTemplateMasDetailAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        obj        = get_object_or_404(PlTemplateMas, id=id, tenant_id=tenant_id)
        serializer = PlTemplateMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        # Empty body → fetch request
        if not request.data:
            obj        = get_object_or_404(PlTemplateMas, id=id, tenant_id=tenant_id)
            serializer = PlTemplateMasSerializer(obj)
            return api_response('true', 0, 'success', '', serializer.data, '')

        # Update
        obj  = get_object_or_404(PlTemplateMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if PlTemplateMas.objects.filter(
            name__iexact=name,
            tenant_id=tenant_id
        ).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Template already exists', '', '')

        data          = request.data.copy()
        buyer_val     = data.get('buyer_id') or data.get('buyer')
        if buyer_val:
            data['buyer'] = buyer_val
        else:
            data.pop('buyer', None)

        serializer = PlTemplateMasSerializer(obj, data=data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Template Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class PlTemplateSBAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data = RawQueryService.fetch_all(
            "SELECT id AS value, name FROM pl_template_mas WHERE status = 1 AND tenant_id = %s ORDER BY name ASC",
            [tenant_id]
        )
        return api_response('false', 0, 'success', '', data, '')


class PlTemplateSBForPlanAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, template_id=None):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        if template_id:
            data = RawQueryService.fetch_all(
                "SELECT id AS value, name FROM pl_template_mas WHERE id = %s AND tenant_id = %s",
                [template_id, tenant_id]
            )
        else:
            data = RawQueryService.fetch_all(
                "SELECT id AS value, name FROM pl_template_mas WHERE status = 1 AND tenant_id = %s ORDER BY name ASC",
                [tenant_id]
            )

        return api_response('false', 0, 'success', '', data, '')


class PlTemplateActivityGetAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):

        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')
        
        product_config = get_product_config(tenant_id)

        master = RawQueryService.fetch_one(
            "SELECT * FROM pl_template_mas WHERE id = %s AND tenant_id = %s",
            [pk, tenant_id]
        )

        template_activity = RawQueryService.fetch_all(
            """SELECT id, template_mas_id, activity_id, duration, source_delay,
                      COALESCE(src_activity_id, -1) AS src_activity_id,
                      sequence, no_of_pcs, sub_srcs
               FROM pl_template_activity
               WHERE template_mas_id = %s AND tenant_id = %s
               ORDER BY sequence""",
            [pk, tenant_id]
        )

        for ta in template_activity:
            activity = RawQueryService.fetch_one(
                """SELECT name, activity_behavior,
                          CASE WHEN type = 'sourcing' THEN 'pre_production' ELSE type END AS type
                   FROM activity_mas WHERE id = %s""",
                [ta['activity_id']]
            )
            ta['name']              = activity['name']              if activity else ''
            ta['activity_behavior'] = activity['activity_behavior'] if activity else ''
            ta['type']              = activity['type']              if activity else ''

            # Convert src_activity_id to string for frontend consistency
            ta['src_activity_id'] = str(ta['src_activity_id']) if ta['src_activity_id'] else '-1'

            if ta.get('sub_srcs'):
                ta['sub_srcs'] = ta['sub_srcs'].split(',')

        all_activity = RawQueryService.fetch_all(
            """SELECT id AS activity_id, name, 0 AS duration, 0 AS selected,
                      CASE WHEN type = 'sourcing' THEN 'pre_production' ELSE type END AS type,
                      activity_behavior
               FROM activity_mas WHERE status = 1 AND tenant_id = %s""",
            [tenant_id]
        )

        data = {
            'master':            master,
            'template_activity': template_activity,
            'all_activity':      all_activity,
            'product_config':      product_config,
        }

        return api_response('false', 0, 'success', '', data, '')


class PlTemplateActivityCloneAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        template_activity = RawQueryService.fetch_all(
            """SELECT template_mas_id, activity_id, duration, source_delay,
                      COALESCE(src_activity_id, -1) AS src_activity_id,
                      sequence, no_of_pcs, sub_srcs
               FROM pl_template_activity
               WHERE template_mas_id = %s AND tenant_id = %s
               ORDER BY sequence""",
            [pk, tenant_id]
        )

        for ta in template_activity:
            activity = RawQueryService.fetch_one(
                """SELECT name, activity_behavior,
                          CASE WHEN type = 'sourcing' THEN 'pre_production' ELSE type END AS type
                   FROM activity_mas WHERE id = %s""",
                [ta['activity_id']]
            )
            ta['name']              = activity['name']              if activity else ''
            ta['type']              = activity['type']              if activity else ''
            ta['activity_behavior'] = activity['activity_behavior'] if activity else ''

            # Convert src_activity_id to string for frontend consistency
            ta['src_activity_id'] = str(ta['src_activity_id']) if ta['src_activity_id'] else '-1'

            if ta.get('sub_srcs'):
                ta['sub_srcs'] = ta['sub_srcs'].split(',')

        return api_response('false', 0, 'success', '', {'template_activity': template_activity}, '')


class PlTemplateActivitySaveAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        postdata    = request.data
        template_id = postdata.get('id')

        # Update durations on master
        PlTemplateMas.objects.filter(pk=template_id, tenant_id=tenant_id).update(
            pre_production_duration = postdata.get('pre_production_duration'),
            production_duration     = postdata.get('production_duration'),
            updated_time            = timezone.now()
        )

        # Save / update activities
        for activity in postdata.get('template_activity', []):
            activity_id = activity.get('id')
            sub_srcs    = activity.get('sub_srcs', '')

            if isinstance(sub_srcs, list):
                sub_srcs = ','.join(str(s) for s in sub_srcs)

            # Convert -1 (OrderSheet) → NULL in DB
            src_activity = activity.get('src_activity_id')
            src_activity_id = None if (src_activity is None or str(src_activity) == '-1') else src_activity

            activity_data = {
                'template_mas_id': template_id,
                'activity_id':     activity.get('activity_id'),
                'duration':        activity.get('duration'),
                'no_of_pcs':       activity.get('no_of_pcs'),
                'src_activity_id': src_activity_id,
                'sub_srcs':        sub_srcs,
                'source_delay':    activity.get('source_delay'),
                'sequence':        activity.get('sequence'),
                'updated_by':      1,
                'updated_time':    timezone.now(),
                'tenant_id':       tenant_id,
            }

            if activity_id:
                PlTemplateActivity.objects.filter(
                    pk=activity_id, tenant_id=tenant_id
                ).update(**activity_data)
            else:
                activity_data.update({
                    'created_by':   1,
                    'created_time': timezone.now(),
                    'session_id':   '',
                })
                PlTemplateActivity.objects.create(**activity_data)

        # Remove deleted activities
        for removed_id in postdata.get('removed_activity', []):
            PlTemplateActivity.objects.filter(pk=removed_id, tenant_id=tenant_id).delete()

        return api_response('true', 0, 'success', 'Template Activity Saved!', '', '')
    

class PlInstantTemplateMasAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['buyer']      = data.get('buyer_id') or data.get('buyer')

        name = data.get('name')
        if PlInstantTemplateMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Template Name Already Exists!', '', '')

        serializer = PlInstantTemplateMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id    = tenant_id,
                created_time = timezone.now(),
                updated_time = timezone.now()
            )
            return api_response('true', 0, 'success', 'Template Saved!', serializer.data, '')
 
        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')
    

class PlInstantTemplateMasDetailAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        obj        = get_object_or_404(PlInstantTemplateMas, id=id, tenant_id=tenant_id)
        serializer = PlInstantTemplateMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        # Empty body → fetch request
        if not request.data:
            obj        = get_object_or_404(PlInstantTemplateMas, id=id, tenant_id=tenant_id)
            serializer = PlInstantTemplateMasSerializer(obj)
            return api_response('true', 0, 'success', '', serializer.data, '')

        # Update
        obj  = get_object_or_404(PlInstantTemplateMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if PlInstantTemplateMas.objects.filter(
            name__iexact=name,
            tenant_id=tenant_id
        ).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Template already exists', '', '')

        data          = request.data.copy()
        buyer_val     = data.get('buyer_id') or data.get('buyer')
        if buyer_val:
            data['buyer'] = buyer_val
        else:
            data.pop('buyer', None)

        serializer = PlInstantTemplateMasSerializer(obj, data=data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Template Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class PlInstantTemplateMasListAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        queryset = PlInstantTemplateMas.objects.filter(
            tenant_id=tenant_id
        ).order_by('id')

        postdata = request.data
        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)
        result_page         = paginator.paginate_queryset(queryset, request)
        serializer          = PlInstantTemplateMasSerializer(result_page, many=True)

        return api_response('false', queryset.count(), '', '', serializer.data, '', 200)
    


class PlInstantTemplateActivityGetAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        master = RawQueryService.fetch_one(
            "SELECT * FROM pl_instant_template_mas WHERE id = %s AND tenant_id = %s",
            [pk, tenant_id]
        )

        template_activity = RawQueryService.fetch_all(
            """SELECT id, template_mas_id, activity_id,  duration,
                      sequence 
               FROM pl_instant_template_activity
               WHERE template_mas_id = %s AND tenant_id = %s
               ORDER BY sequence""",
            [pk, tenant_id]
        )

        for ta in template_activity:
            activity = RawQueryService.fetch_one(
                """SELECT name, activity_behavior,
                          CASE WHEN type = 'sourcing' THEN 'pre_production' ELSE type END AS type
                   FROM activity_mas WHERE id = %s and instant_activity = %s""",
                [ta['activity_id'],'1']
            )
            ta['name']              = activity['name']              if activity else ''
            ta['activity_behavior'] = activity['activity_behavior'] if activity else ''
            ta['type']              = activity['type']              if activity else ''

        all_activity = RawQueryService.fetch_all(
            """SELECT id AS activity_id, name, 0 AS duration, 0 AS selected,
                      CASE WHEN type = 'sourcing' THEN 'pre_production' ELSE type END AS type,
                      activity_behavior
               FROM activity_mas WHERE status = 1 AND tenant_id = %s and instant_activity = %s""",
            [tenant_id,'1']
        )

        data = {
            'master':            master,
            'template_activity': template_activity,
            'all_activity':      all_activity,
        }

        return api_response('false', 0, 'success', '', data, '')


class PlInstantTemplateActivitySaveAPI(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        postdata    = request.data
        template_id = postdata.get('id')

        # Save / update activities
        for activity in postdata.get('template_activity', []):
            activity_id = activity.get('id')

            src_activity = activity.get('src_activity_id')
            src_activity_id = None if (src_activity is None or str(src_activity) == '-1') else src_activity

            activity_data = {
                'template_mas_id': template_id,
                'activity_id':     activity.get('activity_id'),
                'duration':        activity.get('duration'),
                'sequence':        activity.get('sequence'),
                'updated_by':      1,
                'updated_time':    timezone.now(),
                'tenant_id':       tenant_id,
            }

            if activity_id:
                PlInstantTemplateActivity.objects.filter(
                    pk=activity_id, tenant_id=tenant_id
                ).update(**activity_data)
            else:
                activity_data.update({
                    'created_by':   1,
                    'created_time': timezone.now(),
                })
                PlInstantTemplateActivity.objects.create(**activity_data)

        # Remove deleted activities
        for removed_id in postdata.get('removed_activity', []):
            PlInstantTemplateActivity.objects.filter(pk=removed_id, tenant_id=tenant_id).delete()

        return api_response('true', 0, 'success', 'Template Activity Saved!', '', '')
    