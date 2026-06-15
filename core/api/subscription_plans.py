from marshal import version

from core.models.subscription_plans import SubscriptionPlan
from core.serializers.sunscription_plans_serialier import SubscriptionPlanSerializer

from rest_framework.views import APIView
from rest_framework.response import Response

from django.utils import timezone
from core.mixins.adminuser_mixin import AdminUserMixin


class SubscriptionPlanAPI(APIView, AdminUserMixin):
    authentication_classes = []
    permission_classes = []

    def get(self,request,id=None):
        try:
            _,error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            queryset = SubscriptionPlan.objects.filter(
                 deleted_at__isnull=True ,
                 
                ).order_by('-id')
            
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
        


    def post(self, request):
        try:
            _, error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            data = request.data

            modules_access = data.get('modules_access', [])
           

            serializer = SubscriptionPlanSerializer(data=data)
            if serializer.is_valid():
                subscription_plan = serializer.save()
                return Response(
                    {
                        "status": "success",
                        "data": SubscriptionPlanSerializer(subscription_plan).data
                    },
                    status=201
                )
            else:
                return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    def put(self, request, id):
        try:
            _, error_response = self.get_user_or_error(request)
            data=request.data
            if (error_response):
                return error_response
            subscription_plan = SubscriptionPlan.objects.get(id=id, deleted_at__isnull=True)

            if not subscription_plan:
                return Response({"error": "Subscription plan not found"}, status=404)
             
            serializer = SubscriptionPlanSerializer(
                subscription_plan,
                data=data,
                partial=True
            )

            if serializer.is_valid():

                updated_instance = serializer.save(updated_at=timezone.now())  

                return Response(
                    {
                        "message": "Subscription plan updated successfully",
                        "data": SubscriptionPlanSerializer(updated_instance).data
                    },
                    status=200
                )

            return Response(
                serializer.errors,
                status=400
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
        
    def delete(self,request):
        try:
            _,error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            ids=request.data.get("ids",[])
            if not ids: 
                return Response({"error": "No IDs provided"}, status=400)
            subscription_plans = SubscriptionPlan.objects.filter(id__in=ids, deleted_at__isnull=True)
            subscription_plans_count = subscription_plans.count()
            if subscription_plans is None or subscription_plans_count==0:
                return Response({"error": "No subscription plans found for the provided IDs"}, status=404)
            subscription_plans.update(deleted_at=timezone.now(), is_active=False)
            return Response({"status": "success", "message": f"{subscription_plans_count} subscription plans deleted successfully"})
        except Exception as e:
            return Response({"error": str(e)}, status=500)