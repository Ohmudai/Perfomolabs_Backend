from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from core.serializers.user_auth_serializer import UserLoginSerializer
from core.services.user_auth_service import UserAuthService


class UserLoginAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        result, error = UserAuthService.user_login(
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
    
class UserRefreshTokenAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh_token")

        if not refresh_token:
            return Response(
                {"status": "error", "message": "Refresh token required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result, error = UserAuthService.user_refresh_token(
            refresh_token,
            request
        )

        if error:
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