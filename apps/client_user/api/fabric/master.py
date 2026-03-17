from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny
from core.services.api_response  import api_response
from core.services.auth_service import AuthService
from apps.client_user.models.fabric.fabric_godown_mas import MesFabricGodownMas
from apps.client_user.serializers.fabric.fabric_godown_mas_serializer import FabricGodownMasSerializer


class GetFabricGodownList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesFabricGodownMas.objects.all()
        serializer = FabricGodownMasSerializer(data, many=True)

        return api_response('true', '', serializer.data, '')       
                      
    

class FabricGodownMasAPI(APIView):
    
    permission_classes = [AllowAny]
    # authentication_classes = []

    def get(self, request):
        data = MesFabricGodownMas.objects.all()
        serializer = FabricGodownMasSerializer(data, many=True)
        # return Response(serializer.data)

    def post(self, request):
        serializer = FabricGodownMasSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            # return Response(serializer.data, status=status.HTTP_201_CREATED)

        # return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FabricGodownMasDetailAPI(APIView):

    def put(self, request, id):
        obj = MesFabricGodownMas.objects.get(id=id)

        serializer = FabricGodownMasSerializer(obj, data=request.data)

        if serializer.is_valid():
            serializer.save()
            # return Response(serializer.data)

        # return Response(serializer.errors)

    def delete(self, request, id):
        obj = MesFabricGodownMas.objects.get(id=id)
        obj.delete()

        # return Response({"message": "Deleted Successfully"})