from core.models.combinedActivityLog import CombinedActivityLog
from core.serializers.maintanance_login_activity_log_seralizer import CombinedActivityLogSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from core.mixins.adminuser_mixin import AdminUserMixin

class CombinedActivityLogAPI(APIView, AdminUserMixin):

    def get(self, request):
        try:
            _, error_response = self.get_user_or_error(request)

            if error_response:
                return error_response

            queryset = CombinedActivityLog.objects.all().order_by("-created_at")

            serializer = CombinedActivityLogSerializer(
                queryset,
                many=True
            )

            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )

        except Exception as e:
            return Response(
                {
                    "status": "error",
                    "message": str(e)
                },
                status=500
            )