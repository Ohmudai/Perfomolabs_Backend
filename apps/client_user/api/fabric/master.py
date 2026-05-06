from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
import json

# Service & Mixin Imports
from core.services.api_response import api_response
from core.services.auth_service import AuthService
from core.mixins.user_mixin import UserMixin
from apps.client_user.services.raw_query_service import RawQueryService

# Model Imports
from apps.client_user.models.fabric.fabric_godown_mas import MesFabricGodownMas
from apps.client_user.models.fabric.mes_rack_mas import MesRackMas, MesRackLineDetails
from apps.client_user.models.fabric.defect_category_mas import MesDefectCategoryMas
from apps.client_user.models.fabric.defect_mas import MesDefectMas
from apps.client_user.models.fabric.embellishment_mas import MesEmbellishmentMas

# Serializer Imports
from apps.client_user.serializers.fabric.rack_mas_serializer import (
    RackLineDetailsSerializer, RackMasSerializer, RackLineWithNameSerializer
)
from apps.client_user.serializers.fabric.fabric_godown_mas_serializer import FabricGodownMasSerializer
from apps.client_user.serializers.fabric.defect_category_mas_serializer import DefectCategoryMasSerializer
from apps.client_user.serializers.fabric.defect_mas_serializer import DefectMasSerializer
from apps.client_user.serializers.fabric.embellishment_mas_serializer import EmbellishmentMasSerializer

# --- FABRIC GODOWN SECTION ---

class GetFabricGodownList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesFabricGodownMas.objects.filter(tenant_id=tenant_id)
        serializer = FabricGodownMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')

class FabricGodownMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['tenant_id'] = tenant_id

        name = data.get('name')
        if MesFabricGodownMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Fabric Godown name already exists', '', '')

        serializer = FabricGodownMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Fabric Godown Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

class FabricGodownMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesFabricGodownMas, id=id, tenant_id=tenant_id)
        serializer = FabricGodownMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesFabricGodownMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if MesFabricGodownMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Fabric Godown name already exists', '', '')

        serializer = FabricGodownMasSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

# --- DEFECT CATEGORY SECTION ---

class GetDefectCategoryList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesDefectCategoryMas.objects.filter(tenant_id=tenant_id)
        serializer = DefectCategoryMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')

class DefectCategoryMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['tenant_id'] = tenant_id

        name = data.get('name')
        if MesDefectCategoryMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Defect Category already exists', '', '')

        serializer = DefectCategoryMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Defect Category Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

class DefectCategoryMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesDefectCategoryMas, id=id, tenant_id=tenant_id)
        serializer = DefectCategoryMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesDefectCategoryMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if MesDefectCategoryMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Defect Category already exists', '', '')

        serializer = DefectCategoryMasSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

# --- DEFECT MASTER SECTION ---

class GetDefectList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesDefectMas.objects.filter(tenant_id=tenant_id)
        serializer = DefectMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')

class DefectMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['tenant_id'] = tenant_id

        name = data.get('name')
        if MesDefectMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Defect already exists', '', '')

        serializer = DefectMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Defect Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

class DefectMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesDefectMas, id=id, tenant_id=tenant_id)
        serializer = DefectMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesDefectMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if MesDefectMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Defect already exists', '', '')

        serializer = DefectMasSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

# --- EMBELLISHMENT SECTION ---

class GetEmbellishmentList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesEmbellishmentMas.objects.filter(tenant_id=tenant_id)
        serializer = EmbellishmentMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')

class EmbellishmentMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = request.data.copy()
        data['created_by'] = 1
        data['updated_by'] = 1
        data['tenant_id'] = tenant_id

        name = data.get('name')
        if MesEmbellishmentMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Embellishment already exists', '', '')

        serializer = EmbellishmentMasSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Embellishment Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

class EmbellishmentMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesEmbellishmentMas, id=id, tenant_id=tenant_id)
        serializer = EmbellishmentMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesEmbellishmentMas, id=id, tenant_id=tenant_id)
        name = request.data.get('name')

        if MesEmbellishmentMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Embellishment already exists', '', '')

        serializer = EmbellishmentMasSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

# --- RACK SECTION ---

class GetRackList(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesRackMas.objects.filter(tenant_id=tenant_id).order_by('-id')
        serializer = RackMasSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '')

class RackMasAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = json.loads(request.data.get('value'))
        data['created_by'] = 1
        data['updated_by'] = 1
        data['tenant_id'] = tenant_id

        name = data.get('name')
        if MesRackMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exists():
            return api_response('true', 1, 'warning', 'Rack already exists', '', '')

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
                    updated_by=data['updated_by'],
                    tenant_id=tenant_id
                )

            return api_response('true', 0, 'success', 'Rack Added', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation error', serializer.errors, '')

class RackMasDetailAPI(APIView, UserMixin):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesRackMas, id=id, tenant_id=tenant_id)
        serializer = RackMasSerializer(obj)
        return api_response('true', 0, 'success', '', serializer.data, '')

    def post(self, request, id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        obj = get_object_or_404(MesRackMas, id=id, tenant_id=tenant_id)
        data = json.loads(request.data.get('value'))
        name = data.get('name')

        if MesRackMas.objects.filter(name__iexact=name, tenant_id=tenant_id).exclude(id=id).exists():
            return api_response('true', 1, 'warning', 'Rack already exists', '', '')

        data['updated_by'] = 1
        serializer = RackMasSerializer(obj, data=data, partial=True)

        if serializer.is_valid():
            serializer.save()
            # Clean up old lines for this tenant/rack
            MesRackLineDetails.objects.filter(rack_id=id, tenant_id=tenant_id).delete()

            line_details = data.get('line_details', [])
            for line in line_details:
                MesRackLineDetails.objects.create(
                    rack_id=obj, # Using object reference
                    rack_name=line.get('rack_name'),
                    created_by=obj.created_by,
                    updated_by=data['updated_by'],
                    tenant_id=tenant_id
                )

            return api_response('true', 0, 'success', 'Updated Successfully', serializer.data, '')

        return api_response('false', 1, 'error', 'Validation Error', serializer.errors, '')

# --- RAW QUERY & SB SECTION ---

class getDefectCategorySB(APIView, UserMixin):
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        # Filter raw query by tenant_id
        Query = "select id as value, name from mes_defect_category_mas where status = %s and tenant_id = %s;"
        size_data = RawQueryService.fetch_all(Query, [1, tenant_id])
        return api_response('false', '', 'success', '', size_data, '', 200)

class getIssueSB(APIView, UserMixin):
    def post(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error:
            return api_response('false', '', 'error', 'Authentication failed', str(error), '', 401)
        
        # Logic for fetching issue list for sidebar filtered by tenant
        # Query = "SELECT id as value, name FROM mes_issue_mas WHERE tenant_id = %s"
        # data = RawQueryService.fetch_all(Query, [tenant_id])
        return api_response('true', 0, 'success', '', [], '', 200)

class GetRackLineDetails(APIView, UserMixin):
    def get(self, request, rack_id):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        data = MesRackLineDetails.objects.select_related('rack_id').filter(tenant_id=tenant_id)

        if rack_id:
            data = data.filter(rack_id=rack_id)

        data = data.order_by('-id')
        serializer = RackLineWithNameSerializer(data, many=True)
        return api_response('true', 0, 'success', '', serializer.data, '', 200)

class GetRackLineAllottedDetails(APIView, UserMixin):
    def get(self, request):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        line_data = MesRackLineDetails.objects.filter(tenant_id=tenant_id).order_by('-id')

        # Filter the map to only show racks belonging to this tenant
        rack_map = {
            r['id']: r['name']
            for r in MesRackMas.objects.filter(tenant_id=tenant_id).values('id', 'name')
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
                "balance": (float(capacity) * 1.1) - float(allotted)
            })

        return api_response('true', 0, 'success', '', result, '', 200)

class GetRackLineDetail(APIView, UserMixin):
    def get(self, request, pk):
        tenant_id, error = self.get_user_tenat_id(request)
        if error: return error

        try:
            # Enforce tenant check on single object retrieval
            obj = MesRackLineDetails.objects.get(id=pk, tenant_id=tenant_id)

            data = {
                "id": obj.id,
                "rack_id": obj.rack_id_id,
                "rack_name": obj.rack_name,
                "capacity": obj.capacity,
                "allotted": obj.allotted,
                "balance": obj.balance,
                "rack_name_master": obj.rack_id.name if obj.rack_id else None
            }
            return api_response('true', 0, 'success', '', data, '', 200)

        except MesRackLineDetails.DoesNotExist:
            return api_response('false', '', 'error', '', 'Rack line not found', '', 404)
        except Exception as e:
            return api_response('false', '', 'error', '', str(e), '', 500)