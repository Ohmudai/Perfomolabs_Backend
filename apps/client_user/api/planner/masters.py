
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from core.mixins.user_mixin import UserMixin
from django.utils import timezone
from apps.client_user.services.raw_query_service import RawQueryService

from apps.client_user.models.planner.pl_team_mas import  TeamsMasModel
from apps.client_user.models.planner.pl_instant_style_mas import  InstantStyleMasModel

from apps.client_user.serializers.planner.pl_team import  TeamsSerializer
from apps.client_user.serializers.planner.pl_instant_style import  InstantStyleSerializer

from core.services.api_response import api_response

class GetTeamsList(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        # ── base queryset ─────────────────────────────────────────────
        queryset = TeamsMasModel.objects.filter(
            tenant_id=tenant_id
        ).order_by('id')

        # ── search filter ─────────────────────────────────────────────
        postdata = request.data

        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        # ── pagination ────────────────────────────────────────────────
        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = TeamsSerializer(result_page, many=True)

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            serializer.data,
            '',
            200
        )


class TeamsModelAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
        if TeamsMasModel.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Team already exists', '', '')

        serializer = TeamsSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Team Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class TeamsDetailAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(TeamsMasModel, id=id, tenant_id=tenant_id)
        serializer = TeamsSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(TeamsMasModel, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if TeamsMasModel.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Team already exists', '', '')

        serializer = TeamsSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class GetTeamsSB(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        query = "SELECT id AS value, name FROM pl_team_mas WHERE status = %s AND tenant_id = %s;"
        data  = RawQueryService.fetch_all(query, [1, tenant_id])
        return api_response('false', '', 'success', '', data, '', 200)
    

class GetUserSBPl(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        query = "SELECT user_id AS value, concat(first_name,' ', last_name) as name FROM users WHERE is_active = %s AND tenant_id = %s;"
        data  = RawQueryService.fetch_all(query, [1, tenant_id])
        return api_response('false', '', 'success', '', data, '', 200)
    


class GetIstyleList(APIView, UserMixin):
    permission_classes     = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return error

        # ── base queryset ─────────────────────────────────────────────
        queryset = InstantStyleMasModel.objects.filter(
            tenant_id=tenant_id
        ).order_by('id')

        # ── search filter ─────────────────────────────────────────────
        postdata = request.data

        if postdata.get('search'):
            queryset = queryset.filter(
                Q(name__icontains=postdata.get('search'))
            )

        # ── pagination ────────────────────────────────────────────────
        paginator           = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 20)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = InstantStyleSerializer(result_page, many=True)

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            serializer.data,
            '',
            200
        )


class IstyleModelAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        data               = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')
        if InstantStyleMasModel.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Style already exists', '', '')

        serializer = InstantStyleSerializer(data=data)
        if serializer.is_valid():
            serializer.save(
                tenant_id=tenant_id,
                created_time=timezone.now(),
                updated_time=timezone.now()
            )
            return api_response('true', 0, 'success', 'Style Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')


class IstyleDetailAPI(APIView, UserMixin):
    permission_classes    = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj        = get_object_or_404(InstantStyleMasModel, id=id, tenant_id=tenant_id)
        serializer = InstantStyleSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        obj  = get_object_or_404(InstantStyleMasModel, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if InstantStyleMasModel.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Style already exists', '', '')

        serializer = InstantStyleSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_time=timezone.now())
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')


class IstyleSB(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        query = "SELECT id AS value, name FROM pl_instant_style_mas WHERE status = %s AND tenant_id = %s;"
        data  = RawQueryService.fetch_all(query, [1, tenant_id])
        return api_response('false', '', 'success', '', data, '', 200)
    

class GetITemplateSB(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

        query = "SELECT id AS value, name FROM pl_instant_template_mas WHERE status = %s AND tenant_id = %s;"
        data  = RawQueryService.fetch_all(query, [1, tenant_id])
        return api_response('false', '', 'success', '', data, '', 200)