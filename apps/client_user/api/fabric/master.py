from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny
from core.services.api_response  import api_response
from core.services.auth_service import AuthService
from apps.client_user.models.fabric.fabric_godown_mas import MesFabricGodownMas
from apps.client_user.models.fabric.mes_rack_mas import MesRackMas, MesRackLineDetails
from apps.client_user.serializers.fabric.rack_mas_serializer import RackLineDetailsSerializer,RackMasSerializer,RackLineWithNameSerializer
from apps.client_user.serializers.fabric.fabric_godown_mas_serializer import FabricGodownMasSerializer
from apps.client_user.models.fabric.defect_category_mas import MesDefectCategoryMas
from apps.client_user.serializers.fabric.defect_category_mas_serializer import DefectCategoryMasSerializer
from apps.client_user.models.fabric.defect_mas import MesDefectMas
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas
from apps.client_user.serializers.fabric.defect_mas_serializer import DefectMasSerializer
from apps.client_user.serializers.fabric.embellishment_mas_serializer import EmbellishmentMasSerializer
from django.shortcuts import get_object_or_404
import json
from apps.client_user.services.raw_query_service import RawQueryService


class GetFabricGodownList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesFabricGodownMas.objects.all()
        serializer = FabricGodownMasSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class FabricGodownMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        # ✅ Duplicate Check
        if MesFabricGodownMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Fabric Godown name already exists',
                '',
                ''
            )

        serializer = FabricGodownMasSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Fabric Godown Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )

class FabricGodownMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MesFabricGodownMas, id=id)

        serializer = FabricGodownMasSerializer(obj)

        return api_response('true',0,'success', '', serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(MesFabricGodownMas, id=id)

        name = request.data.get('name')

        # ✅ Duplicate Check excluding current record
        if MesFabricGodownMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Fabric Godown name already exists',
                '',
                ''
            )

        serializer = FabricGodownMasSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )


class GetDefectCategoryList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesDefectCategoryMas.objects.all()
        serializer = DefectCategoryMasSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class DefectCategoryMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        # ✅ Duplicate Check
        if MesDefectCategoryMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Defect Category already exists',
                '',
                ''
            )

        serializer = DefectCategoryMasSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Defect Category Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class DefectCategoryMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MesDefectCategoryMas, id=id)

        serializer = DefectCategoryMasSerializer(obj)

        return api_response('true',0,'success','',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(MesDefectCategoryMas, id=id)

        name = request.data.get('name')

      
        if MesDefectCategoryMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Defect Category already exists',
                '',
                ''
            )

        serializer = DefectCategoryMasSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )
class GetDefectList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesDefectMas.objects.all()
        serializer = DefectMasSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')       
                      
    
class DefectMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

     
        if MesDefectMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Defect  already exists',
                '',
                ''
            )

        serializer = DefectMasSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Defect  Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class DefectMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MesDefectMas, id=id)

        serializer = DefectMasSerializer(obj)

        return api_response('true',0,'success','',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(MesDefectMas, id=id)

        name = request.data.get('name')

      
        if MesDefectMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Defect  already exists',
                '',
                ''
            )

        serializer = DefectMasSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )        


class GetEmbellishmentList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesEmbellishmentMas.objects.all()
        serializer = EmbellishmentMasSerializer(data, many=True)

        return api_response('true',0,'success', '', serializer.data,'')
                       
    
class EmbellishmentMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = request.data.copy()

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        if MesEmbellishmentMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Embellishment already exists',
                '',
                ''
            )

        serializer = EmbellishmentMasSerializer(data=data)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Embellishment Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )
 
class EmbellishmentMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MesEmbellishmentMas, id=id)

        serializer = EmbellishmentMasSerializer(obj)

        return api_response('true',0,'success','',serializer.data,'')

    def post(self, request, id):

        obj = get_object_or_404(MesEmbellishmentMas, id=id)

        name = request.data.get('name')

      
        if MesEmbellishmentMas.objects.filter(name__iexact=name).exclude(id=id).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Embellishment already exists',
                '',
                ''
            )

        serializer = EmbellishmentMasSerializer(obj, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )        



class GetRackList(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        data = MesRackMas.objects.all().order_by('-id')

        serializer = RackMasSerializer(data, many=True)

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            ''
        )


class RackMasAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        data = json.loads(request.data.get('value'))

        data['created_by'] = 1
        data['updated_by'] = 1

        name = data.get('name')

        # Duplicate Check
        if MesRackMas.objects.filter(name__iexact=name).exists():
            return api_response(
                'true',
                1,
                'warning',
                'Rack already exists',
                '',
                ''
            )

        serializer = RackMasSerializer(data=data)

        if serializer.is_valid():

            rack = serializer.save()

            line_details = data.get('line_details', [])

            for line in line_details:

                MesRackLineDetails.objects.create(
                    rack_id=rack,
                    rack_name=line.get('rack_name'),
                    capacity=line.get('capacity'),
                    created_by=data['created_by'],
                    updated_by=data['updated_by']
                )

            return api_response(
                'true',
                0,
                'success',
                'Rack Added',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation error',
            serializer.errors,
            ''
        )


class RackMasDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):

        obj = get_object_or_404(MesRackMas, id=id)

        serializer = RackMasSerializer(obj)

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            ''
        )


    def post(self, request, id):

        obj = get_object_or_404(MesRackMas, id=id)

        data = json.loads(request.data.get('value'))

        name = data.get('name')

       
        if MesRackMas.objects.filter(name__iexact=name).exclude(id=id).exists():

            return api_response(
                'true',
                1,
                'warning',
                'Rack already exists',
                '',
                ''
            )

        data['updated_by'] = 1

        serializer = RackMasSerializer(obj, data=data, partial=True)

        if serializer.is_valid():

            serializer.save()

           
            MesRackLineDetails.objects.filter(rack_id=id).delete()

           
            line_details = data.get('line_details', [])

            for line in line_details:

                MesRackLineDetails.objects.create(
                    rack_id=id,
                    rack_name=line.get('rack_name'),
                    created_by=obj.created_by,
                    updated_by=data['updated_by']
                )

            return api_response(
                'true',
                0,
                'success',
                'Updated Successfully',
                serializer.data,
                ''
            )

        return api_response(
            'false',
            1,
            'error',
            'Validation Error',
            serializer.errors,
            ''
        )

class getDefectCategorySB(APIView) :
     
    def post(self,request) :

        Query = "select id as value,name from mes_defect_category_mas where status = %s;"

        size_data = RawQueryService.fetch_all(Query, [1])
        
        return api_response('false','', 'success','',size_data,'',200)     


class GetRackLineDetails(APIView):

    def get(self, request,rack_id):

        data = MesRackLineDetails.objects.select_related('rack_id')

        if rack_id:
            data = data.filter(rack_id=rack_id)

        data = data.order_by('-id')

        serializer = RackLineWithNameSerializer(data, many=True)

        return api_response(
            'true',
            0,
            'success',
            '',
            serializer.data,
            '',
            200
        )  

class GetRackLineAllottedDetails(APIView):

    def get(self, request):

        line_data = MesRackLineDetails.objects.all().order_by('-id')

        rack_map = {
            r['id']: r['name']
            for r in MesRackMas.objects.values('id', 'name')
        }

        result = []

        for obj in line_data:

            rid = obj.rack_id_id

            capacity = obj.capacity or 0
            allotted = obj.allotted or 0

            result.append({
                "id": obj.id,
                "rack_id": rid,
                "rack_name": rack_map.get(rid),
                "line_name": obj.rack_name,
                "capacity": capacity,
                "allotted": allotted,
                "balance": (capacity * 1.1) - allotted
            })

        return api_response(
            'true',
            0,
            'success',
            '',
            result,
            '',
            200
        )
    
class GetRackLineDetail(APIView):

    def get(self, request, pk):

        try:
            obj = MesRackLineDetails.objects.get(id=pk)

            data = {
                "id":       obj.id,
                "rack_id":  obj.rack_id_id,        # raw integer FK
                "rack_name": obj.rack_name,         # CharField
                "capacity": obj.capacity,
                "allotted": obj.allotted,
                "balance":  obj.balance,
                "rack_name_master": obj.rack_id.name  # from related MesRackMas
            }

            return api_response('true', 0, 'success', '', data, '', 200)

        except MesRackLineDetails.DoesNotExist:
            return api_response('false', '', 'error', '', 'Rack line not found', '', 404)

        except Exception as e:
            return api_response('false', '', 'error', '', str(e), '', 500)