from core.models.subscription_plans import SubscriptionPlan
from core.serializers.sunscription_plans_serialier import SubscriptionPlanSerializer

from rest_framework.views import APIView
from rest_framework.response import Response
from core.mixins.user_mixin import UserMixin



class UserSubscriptionPlanAPI(APIView, UserMixin):
    authentication_classes = []
    permission_classes = []

    def get(self,request,id=None):
        try:
            _,error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            queryset = SubscriptionPlan.objects.filter(
                 deleted_at__isnull=True ,
                 
                )
          
            
            if id:
                queryset = queryset.filter(id=id)
                if not queryset:
                    return Response({"error": "Subscription plan not found"}, status=404)
                serializer = SubscriptionPlanSerializer(queryset,many=True)
                return Response(
                    {
                        "status": "success",
                        "data": serializer.data
                    }
                )
         
            
            serializer = SubscriptionPlanSerializer(queryset,many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)