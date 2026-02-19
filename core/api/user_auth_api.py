from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.serializers.user_auth_serializer import UserLoginSerializer
from core.services.user_auth_service import UserAuthService


class UserLoginAPI(APIView):

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        result, error = UserAuthService.user_login(
            serializer.validated_data["username"],
            serializer.validated_data["password"],
        )

        if error:
            return Response(
                {"status": "error", "message": error},
                status=401
            )

        return Response(
            {"status": "success", **result},
            status=200
        )