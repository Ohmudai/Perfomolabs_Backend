from core.models.subscription_notification_log import NotificationLog
from core.serializers.subscription_notificaltionlog_serializer import NotificationLogSerializer
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from core.mixins.adminuser_mixin import AdminUserMixin

class NotificationlogAPI(APIView, AdminUserMixin):
    def get(self,request):
        try:
            _, error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            queryset = NotificationLog.objects.filter( subscription_cycle_id__is_active=True
        ).order_by('-id')
            
            
            serializer = NotificationLogSerializer(queryset,many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
   
