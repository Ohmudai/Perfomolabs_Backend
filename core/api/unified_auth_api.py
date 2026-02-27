from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from core.serializers.unified_auth_serializer import UnifiedLoginSerializer
from core.services.unified_login_service import UnifiedLoginService


class UnifiedLoginAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            serializer = UnifiedLoginSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            result, error = UnifiedLoginService.unified_login(
                serializer.validated_data["email"],
                serializer.validated_data["password"],
                request
            )

            if error:
                # Rate limit
                if isinstance(error, dict) and error.get("code") == "RATE_LIMITED":
                    return Response(
                        {"status": "error", "message": error["message"]},
                        status=status.HTTP_429_TOO_MANY_REQUESTS
                    )

                # Account inactive
                if error in ["Account inactive", "Account is inactive"]:
                    return Response(
                        {"status": "error", "message": error},
                        status=status.HTTP_403_FORBIDDEN
                    )

                # Invalid credentials
                return Response(
                    {"status": "error", "message": error},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            return Response(
                {
                    "status": "success",
                    "message": "Login successful",
                    **result
                },
                status=status.HTTP_200_OK
            )

        except Exception:
            return Response(
                {
                    "status": "error",
                    "message": "Internal server error"
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )