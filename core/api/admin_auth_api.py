from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from core.serializers.admin_auth_serializer import AdminLoginSerializer
from core.services.auth_service import AuthService


class AdminLoginAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        serializer = AdminLoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {"success": False, "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = AuthService.admin_login(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
            ip_address=request.META.get("REMOTE_ADDR"),
            user_agent=request.META.get("HTTP_USER_AGENT")
        )

        if not result["success"]:
            return Response(
                result,
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            result,
            status=status.HTTP_200_OK
        )

class AdminLogoutAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return Response(
                {"status": "error", "message": "Authorization token missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        session_token = auth_header.split(" ")[1]

        success, error = AuthService.admin_logout(session_token)

        if error:
            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            {"status": "success", "message": "Logged out successfully"},
            status=status.HTTP_200_OK
        )