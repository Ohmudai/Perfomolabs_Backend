from django.contrib.auth import get_user_model
from core.serializers.admin_user_serializer import AdminUserListSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from core.models.admin.admin_users import AdminUser

class UserListAPI(APIView):
    authentication_classes = []
    permission_classes = [IsAuthenticated]  

    def get(self, request):
        try:
            users = AdminUser.objects.filter(
                is_super_admin=False,
                deleted_at__isnull=True
            ).order_by('-created_at')
            
            serializer = AdminUserListSerializer(users, many=True)

            return Response({
                "status": "success",
                "users": serializer.data,
                "count": users.count()
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {"status": "error", "message": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )