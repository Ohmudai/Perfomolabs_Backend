from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from core.models.admin.admin_users import AdminUser
from core.models import User
from core.serializers.client_user_serializer import UserDetailSerializer
from django.utils.timezone import now

class AdminNormalUserDetailAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_from_token(self, request):
        try:
            auth_header = request.headers.get("Authorization")

            if not auth_header:
                return None

            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)
            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            if not user_id:
                return None

            return AdminUser.objects.filter(admin_user_id=user_id).first()

        except Exception:
            return None

    def get(self, request, pk):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        user = User.objects.filter(user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = UserDetailSerializer(user)
        return Response({
            "status": "success",
            "data": serializer.data
        })

    def put(self, request, pk):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        if not admin.is_super_admin:
            return Response({"error": "Forbidden"}, status=403)

        user = User.objects.filter(user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = UserDetailSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": "success",
                "message": "User updated successfully",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)

    def patch(self, request, pk):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        if not admin.is_super_admin:
            return Response({"error": "Forbidden"}, status=403)

        user = User.objects.filter(user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = UserDetailSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": "success",
                "message": "User partially updated",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)
    
    def delete(self, request, pk):
        
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        if not admin.is_super_admin:
            return Response({"error": "Forbidden"}, status=403)

        user = User.objects.filter(user_id=pk, deleted_at__isnull=True).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        # Soft delete
        user.deleted_at = now()
        user.save()

        return Response({
            "status": "success",
            "message": "User deleted successfully"
        })
    
class AdminBulkUserDeleteAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_from_token(self, request):
        try:
            auth_header = request.headers.get("Authorization")
            if not auth_header:
                return None

            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)
            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            return AdminUser.objects.filter(admin_user_id=user_id).first()
        except Exception:
            return None

    def delete(self, request):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        if not admin.is_super_admin:
            return Response({"error": "Forbidden"}, status=403)

        user_ids = request.data.get("user_ids", [])

        if not user_ids:
            return Response({"error": "user_ids list required"}, status=400)

        users = User.objects.filter(user_id__in=user_ids, deleted_at__isnull=True)

        count = users.count()

        # Soft delete
        users.update(deleted_at=now())

        return Response({
            "status": "success",
            "message": f"{count} users deleted successfully"
        })