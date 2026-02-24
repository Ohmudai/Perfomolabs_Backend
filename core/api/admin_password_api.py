from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status

from core.services.password_service import PasswordService
from rest_framework_simplejwt.tokens import AccessToken


class AdminForgetPasswordAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response(
                {"status": "error", "message": "Email is required"},
                status=400
            )

        email = email.strip().lower() 

        # ✅ MUST be exactly "admin"
        result = PasswordService.request_reset("admin", email)

        return Response(result, status=status.HTTP_200_OK)


class AdminResetPasswordAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        result, error = PasswordService.reset_password(
            "admin",
            request.data.get("token"),
            request.data.get("new_password"),
            request.data.get("confirm_password"),
        )

        if error:
            return Response({"status": "error", "message": error}, status=400)

        return Response(result, status=200)


class AdminChangePasswordAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        auth = request.headers.get("Authorization")

        if not auth or not auth.startswith("Bearer "):
            return Response(
                {"status": "error", "message": "Authorization token missing"},
                status=401
            )

        token = auth.split(" ")[1]

        try:
            decoded = AccessToken(token)
            admin_id = decoded.get("admin_user_id")
        except Exception:
            return Response(
                {"status": "error", "message": "Invalid or expired token"},
                status=401
            )

        result, error = PasswordService.change_password(
            "admin",
            admin_id,
            request.data.get("old_password"),
            request.data.get("new_password"),
            request.data.get("confirm_password"),
        )

        if error:
            return Response({"status": "error", "message": error}, status=400)

        return Response(result, status=200)
        return Response(result, status=200)