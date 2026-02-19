from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from core.serializers.admin_auth_serializer import AdminLoginSerializer
from core.services.auth_service import AuthService


class AdminLoginAPI(APIView):

    def post(self, request):

        serializer = AdminLoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        result, error = AuthService.admin_login(username, password)

        if error:
            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            {
                "status": "success",
                "access_token": result["access_token"],
                "refresh_token": result["refresh_token"],
                "admin_uid": result["admin_uid"],
                "username": result["username"],
            },
            status=status.HTTP_200_OK
        )
