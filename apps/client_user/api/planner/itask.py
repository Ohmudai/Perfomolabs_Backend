
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from core.mixins.user_mixin import UserMixin
from django.utils import timezone
from apps.client_user.services.raw_query_service import RawQueryService

from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateActivity

from apps.client_user.serializers.planner.pl_instant_template import  PlInstantTemplateActivitySerializer

from core.services.api_response import api_response

class GetInstantTmpData(APIView, UserMixin):
    
    permission_classes    = []
    authentication_classes = []

    def post(self, request, template_mas_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', 1, 'error', 'Tenant identification failed', '', '')

          
        RawData = PlInstantTemplateActivity.objects.select_related(
        'activity').filter(template_mas_id = template_mas_id, tenant_id = tenant_id)
        
        serializer = PlInstantTemplateActivitySerializer(RawData, many=True)
        
        return api_response('false','', 'success','', serializer.data,'',200)