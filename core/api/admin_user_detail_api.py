from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from core.models.admin.admin_users import AdminUser
from core.serializers.admin_user_serializer import AdminUserDetailSerializer


class AdminUserDetailAPI(APIView):

    def get_admin_from_token(self, request):
        try:
            token = request.headers.get("Authorization").split(" ")[1]
            decoded = AccessToken(token)
            user_id = decoded.get("user_id")

            return AdminUser.objects.filter(admin_user_id=user_id).first()
        except:
            return None

    def get(self, request, pk):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        user = AdminUser.objects.filter(admin_user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = AdminUserDetailSerializer(user)
        return Response({"status": "success", "data": serializer.data})

    def put(self, request, pk):
        admin = self.get_admin_from_token(request)
        if not admin:
            return Response({"error": "Unauthorized"}, status=401)

        if not admin.is_super_admin:
            return Response({"error": "Forbidden"}, status=403)

        user = AdminUser.objects.filter(admin_user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = AdminUserDetailSerializer(user, data=request.data)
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

        user = AdminUser.objects.filter(admin_user_id=pk).first()
        if not user:
            return Response({"error": "User not found"}, status=404)

        serializer = AdminUserDetailSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": "success",
                "message": "User partially updated",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)