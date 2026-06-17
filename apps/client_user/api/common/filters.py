
from core.mixins.user_mixin import UserMixin
from rest_framework.views import APIView
from django.db.models import F, Q
from core.services.api_response  import api_response

from apps.client_user.models.fabric.order_entry import CbrEntry

class getCbrFilter(APIView, UserMixin):
     
    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error      

        size_data = CbrEntry.objects.filter(completed= 0, tenant_id=tenant_id).annotate(value=F('id'),name = F('cbr_no'), style_name=F('style__name')).values('value', 'name','style__name')

        for dt in size_data :
          dt['name'] =   f"{dt['style__name']} /  {dt['name']}"
        
        return api_response('false','','success','',size_data,'',200)
