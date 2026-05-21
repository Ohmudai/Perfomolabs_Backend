from core.models.terms_and_conditions import TermsAndCondition
from core.serializers.terms_and_conditions_serializer import TermsAndConditionSerializer
from core.models.user.users import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone

class TermsAndConditionAPIUser(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
       

        try:
            decoded = AccessToken(token)
            print("Decoded token:", decoded)  # Debugging line
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id") or decoded.get("id")

        if not user_id:
            return None, Response({"error": "Invalid token"}, status=401)

        user = User.objects.filter(user_id=user_id).first() or User.objects.filter(id=user_id).first()
      

        if not user:
            return None, Response({"error": "User not found"}, status=401)


        return user, None

    def get(self, request,id=None):
        try:
            _,error_response = self.get_admin_user(request)
            if (error_response):
                return error_response
            
            if id:
                terms = TermsAndCondition.objects.filter(company_id=id, deleted_at__isnull=True,is_active=True).first()
                if not terms:
                    return Response({"error": "Terms and conditions not found"}, status=404)
                serializer = TermsAndConditionSerializer(terms)
                return Response(
                    {
                        "status": "success",
                        "data": serializer.data
                    }
        
                )
            
            terms = TermsAndCondition.objects.filter(deleted_at__isnull=True,is_active=True).first()
            if not terms:
                return Response({"error": "Terms and conditions not found"}, status=404)
            serializer = TermsAndConditionSerializer(terms)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
        
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
  
