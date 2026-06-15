from core.models.subscription_cycle import SubscriptionCycle
from core.models.subscription_plans import SubscriptionPlan
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from core.serializers.company_subscription_serializer import CompanySubscriptionSerializer
from core.models.company_subscriptions import CompanySubscription
from core.mixins.user_mixin import UserMixin
class UserCompanySubscriptionPlanAPI(APIView, UserMixin):
    authentication_classes = []
    permission_classes = []


    def get(self, request, company_id=None):

        try:
            _, error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            queryset = CompanySubscription.objects.filter(
        ).order_by('-id')
            
            if company_id:
                queryset = queryset.filter(tenant__company=company_id, is_active=True)
                if not queryset:
                    return Response({"error": "Company subscription not found"}, status=404)
                serializer = CompanySubscriptionSerializer(queryset,many=True)
                return Response(
                    {
                        "status": "success",
                        "data": serializer.data
                    }
                )
            
            serializer = CompanySubscriptionSerializer(queryset,many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)