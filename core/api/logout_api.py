from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from core.services.logout_service import LogoutService


class AdminLogoutAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        auth = request.headers.get("Authorization")

        if not auth or not auth.startswith("Bearer "):
            return Response(
                {"status": "error", "message": "Authorization token missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = auth.split(" ")[1]

        success, error = LogoutService.logout(token, request)

        if error:
            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            {"status": "success"},
            status=status.HTTP_200_OK
        )


class UserLogoutAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        auth = request.headers.get("Authorization")

        if not auth or not auth.startswith("Bearer "):
            return Response(
                {"status": "error", "message": "Authorization token missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = auth.split(" ")[1]

        success, error = LogoutService.logout(token, request)

        if error:
            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(
            {"status": "success"},
            status=status.HTTP_200_OK
        )