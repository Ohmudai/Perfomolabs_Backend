from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from core.models.auth.session_authentication import SessionAuthentication

from core.serializers.admin_auth_serializer import AdminLoginSerializer
from core.services.auth_service import AuthService


class AdminLoginAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = AdminLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        result, error = AuthService.admin_login(
            serializer.validated_data["identifier"],
            serializer.validated_data["password"],
            request
        )

        if error:
            if isinstance(error, dict) and error.get("code") == "RATE_LIMITED":
                return Response(
                    {"status": "error", "message": error["message"]},
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )

            if error == "Account is inactive":
                return Response(
                    {"status": "error", "message": error},
                    status=status.HTTP_403_FORBIDDEN
                )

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
    
class AdminRefreshTokenAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh_token")

        if not refresh_token:
            return Response(
                {"status": "error", "message": "Refresh token required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result, error = AuthService.admin_refresh_token(
            refresh_token,
            request
        )

        if error:
            if isinstance(error, dict) and error.get("code") == "RATE_LIMITED":
                return Response(
                    {"status": "error", "message": error["message"]},
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )

            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            {
                "status": "success",
                "message": "Token refreshed successfully",
                **result
            },
            status=status.HTTP_200_OK
        )


class AdminSessionCheckAPI(APIView):
    """
    Simple session validation endpoint for admin.
    Returns 200 if session is valid, 401 if session is invalid/expired/logged in elsewhere.
    """
    authentication_classes = [SessionAuthentication]
    
    def get(self, request):
        # If we reach here, the session is valid (SessionAuthentication handles validation)
        return Response(
            {"status": "success", "message": "Session is valid"},
            status=status.HTTP_200_OK
        )