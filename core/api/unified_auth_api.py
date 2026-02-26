from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from core.serializers.unified_auth_serializer import UnifiedLoginSerializer
from core.services.unified_login_service import UnifiedLoginService


class UnifiedLoginAPI(APIView):
    """
    Unified login API endpoint for all user types.
    
    This endpoint handles authentication for:
    - Super Admin
    - Admin
    - Admin-User
    - Regular User
    
    The system automatically detects the user type based on credentials.
    """
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UnifiedLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        result, error = UnifiedLoginService.unified_login(
            serializer.validated_data["email"],
            serializer.validated_data["password"],
        )

        if error:
            return Response(
                {"status": "error", "message": error},
                status=401
            )

        return Response(
            {
                "status": "success",
                "message": "Login successful",
                **result
            },
            status=200
        )
