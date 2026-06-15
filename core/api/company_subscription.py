from core.models.subscription_cycle import SubscriptionCycle
from core.models.subscription_plans import SubscriptionPlan
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from core.serializers.company_subscription_serializer import CompanySubscriptionSerializer
from core.models.company_subscriptions import CompanySubscription
from core.mixins.adminuser_mixin import AdminUserMixin
class CompanySubscriptionAPI(APIView, AdminUserMixin):
    authentication_classes = []
    permission_classes = []


    def get(self, request, id=None):

        try:
            _, error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            queryset = CompanySubscription.objects.filter(
        ).order_by('-id')
            
            if id:
                queryset = queryset.filter(id=id)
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
    

    def post(self, request):
        try:
            admin_user, error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            data = request.data.copy()

            # Validate required fields
            required_fields = ['tenant', 'subscription_plan']

            errors = []

            for field in required_fields:
                if not data.get(field):
                    errors.append(f"{field} is required")

            if errors:
                return Response(
                    {
                        "message": errors
                    },
                    status=400
            )
            existing_company_subscription = CompanySubscription.objects.filter(
             tenant_id=data.get('tenant'),
             deleted_at__isnull=True,
             is_active=True
             
            ).first()
            if existing_company_subscription:
                return Response({"error":"Subscription already exist"},status=404)
            #Get subscription plan
            subscription_plan_id = data.get('subscription_plan')
            if not subscription_plan_id:
                return Response({"error": "Subscription plan is required"}, status=400)
            try:
                subscription_plan = SubscriptionPlan.objects.get(id=subscription_plan_id)
            except SubscriptionPlan.DoesNotExist:
                return Response({"error": "Subscription plan not found"}, status=404)
            
            duration_days = subscription_plan.duration_days
            start_date = timezone.now()
            end_date = start_date + timezone.timedelta(days=duration_days)
            data['start_date'] = start_date
            data['end_date'] = end_date
            data['created_by'] = admin_user.admin_user_id

            serializer = CompanySubscriptionSerializer(data=data)
            if serializer.is_valid():
                company_subscription = serializer.save()
                #create subscription cycle
                SubscriptionCycle.objects.create(
                company_subscription=company_subscription,
                plan=subscription_plan,
                start_date=start_date,
                end_date=end_date,
                is_active=True
                )
                return Response(
                    {
                        "status": "success",
                        "data": CompanySubscriptionSerializer(company_subscription).data
                    },
                    status=201
                )
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
    def put(self, request, id):
        try:
            admin_user, error_response = self.get_user_or_error(request)

            if error_response:
                return error_response

            data = request.data.copy()
            

           
            try:
                company_subscription = CompanySubscription.objects.get(id=id)
            except CompanySubscription.DoesNotExist:
                return Response(
                    {"error": "Company subscription not found"},
                    status=400
                )
                

            
            if (not company_subscription.is_active):
                duration_days = company_subscription.subscription_plan.duration_days

                data["start_date"] = timezone.now()
                data["end_date"] = timezone.now() + timezone.timedelta(
                    days=duration_days
                )
                # deactivate old cycle
                SubscriptionCycle.objects.filter(
                    company_subscription=company_subscription,
                    is_active=True
                ).update(is_active=False)

                # create new cycle
                SubscriptionCycle.objects.create(
                    company_subscription=company_subscription,
                    plan=company_subscription.subscription_plan,
                    start_date=data["start_date"],
                    end_date=data["end_date"],
                    is_active=True
                )

            new_tenant_id = data.get('tenant')

            if new_tenant_id:
                existing_subscription = CompanySubscription.objects.filter(
                    tenant_id=new_tenant_id,
                ).exclude(id=company_subscription.id).first()

                if existing_subscription:
                    return Response(
                        {
                            "error": "Subscription already exists for this tenant"
                        },
                        status=400
                    )


            
            new_subscription_plan_id = data.get('subscription_plan')

            if new_subscription_plan_id:

               
                if int(new_subscription_plan_id) != company_subscription.subscription_plan.id:

                    try:
                        subscription_plan = SubscriptionPlan.objects.get(
                            id=new_subscription_plan_id
                        )
                    except SubscriptionPlan.DoesNotExist:
                        return Response(
                            {"error": "Subscription plan not found"},
                            status=400
                        )
                    duration_days = subscription_plan.duration_days
                    end_date = timezone.now() + timezone.timedelta(
                        days=duration_days
                    )

                    data['end_date'] = end_date
                    SubscriptionCycle.objects.filter(
                    company_subscription=company_subscription,
                    is_active=True
                    ).update(is_active=False)
                    SubscriptionCycle.objects.create(
                    company_subscription=company_subscription,
                    plan=SubscriptionPlan.objects.get(id=new_subscription_plan_id),
                    start_date=timezone.now(),
                    end_date=end_date,
                    is_active=True
                    )

            
            data['updated_at'] = timezone.now()
            data['updated_by'] = admin_user.admin_user_id
            data["deleted_at"] = None
            

            serializer = CompanySubscriptionSerializer(
                company_subscription,
                data=data,
                partial=True
            )

            if serializer.is_valid():

                updated_company_subscription = serializer.save()
                

                return Response(
                    {
                        "status": "success",
                        "data": CompanySubscriptionSerializer(
                            updated_company_subscription
                        ).data
                    },
                    status=200
                )

            return Response(
                serializer.errors,
                status=400
            )

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=500
            )
    def delete(self,request):
        try:
            _,error_response = self.get_user_or_error(request)
            if (error_response):
                return error_response
            ids=request.data.get("ids",[])
            if not ids: 
                return Response({"error": "No IDs provided"}, status=400)
            company_subscription_plans = CompanySubscription.objects.filter(id__in=ids, deleted_at__isnull=True)
            subscription_plans_count = company_subscription_plans.count()
            if company_subscription_plans is None or subscription_plans_count==0:
                return Response({"error": "No subscription plans found for the provided IDs"}, status=404)
            SubscriptionCycle.objects.filter(
            company_subscription_id__in=ids
                ).update(
                    is_active=False,   
                )
            company_subscription_plans.update(deleted_at=timezone.now(), is_active=False)
            return Response({"status": "success", "message": f"{subscription_plans_count} company subscription plans deleted successfully"})
        except Exception as e:
            return Response({"error": str(e)}, status=500)


