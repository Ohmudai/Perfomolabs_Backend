from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from core.models.admin.admin_users import AdminUser
from core.serializers.admin_user_serializer import AdminUserDetailSerializer


class AdminUserAPI(APIView):
    authentication_classes = []
    permission_classes = []