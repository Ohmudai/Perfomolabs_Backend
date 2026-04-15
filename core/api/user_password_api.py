# user_password_api.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from core.services.password_service import PasswordService


class UserForgetPasswordAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        result = PasswordService.request_reset("user", email)
        return Response(result, status=status.HTTP_200_OK)


class UserResetPasswordAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        result, error = PasswordService.reset_password(
            "user",
            request.data.get("token"),
            request.data.get("new_password"),
            request.data.get("confirm_password"),
        )

        if error:
            return Response({"status": "error", "message": error}, status=400)

        return Response(result, status=200)


class UserChangePasswordAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        auth = request.headers.get("Authorization")

        if not auth or not auth.startswith("Bearer "):
            return Response(
                {"status": "error", "message": "Authorization token missing"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token = auth.split(" ")[1]

        try:
            decoded = AccessToken(token)
            user_id = decoded.get("user_id") or decoded.get("admin_user_id")
        except Exception:
            return Response(
                {"status": "error", "message": "Invalid or expired token"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        result, error = PasswordService.change_password(
            "user",
            user_id,
            request.data.get("old_password"),
            request.data.get("new_password"),
            request.data.get("confirm_password"),
        )

        if error:
            return Response(
                {"status": "error", "message": error},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(result, status=status.HTTP_200_OK)