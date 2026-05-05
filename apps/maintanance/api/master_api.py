import json
import io
import csv
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.client_user.paginators.common.pagination import MasterPagination
# from apps.maintanance.models import (
#     AssetModel, AssetCategory, Vendor, Location, Department,
#     Tenant, Company, Asset,
#     AMCContract, AMCMachineMapping, DepreciationMaster, ActivityLog
# )
from core.models import ( Department, Company, Tenant, User )

from apps.maintanance.models import (
    AssetModel, AssetCategory, Vendor, Location, Asset,
    AMCContract, AMCMachineMapping, DepreciationMaster, ActivityLog
)
from core.serializers.user_auth_serializer import( DepartmentSerializer )

from apps.maintanance.serializers.asset_serializer import (
    AssetModelSerializer, AssetCategorySerializer, LocationSerializer,
    AMCContractSerializer, AMCMachineMappingSerializer,
    DepreciationMasterSerializer, ActivityLogSerializer
)

try:
    import openpyxl
except ImportError:
    openpyxl = None


def parse_request_data(request):
    """Parse request data whether it's JSON or FormData"""
    if request.content_type and 'application/json' in request.content_type:
        try:
            return json.loads(request.body)
        except Exception:
            return {}
    else:
        data = {}
        for key in request.POST:
            data[key] = request.POST[key]
        return data


def get_default_tenant_and_company():
    """Get or create default tenant and company"""
    tenant = Tenant.objects.first()
    if not tenant:
        tenant = Tenant.objects.create(name="Default Tenant", subdomain="default")

    company = Company.objects.filter(tenant=tenant).first()
    if not company:
        company = Company.objects.create(
            tenant=tenant, name="Default Company",
            company_type="Private", code="DEF",
            address="Auto", phone="0000000000", email="auto@test.com"
        )

    return tenant, company


# ================= MODEL NUMBER MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class ModelNumberMasterListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """List all model numbers with search and pagination"""
        try:
            models = AssetModel.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('category', 'oem_vendor').order_by('-id')

            # Search
            search = request.GET.get('search', '').strip()
            if search:
                models = models.filter(
                    Q(model_number__icontains=search) |
                    Q(model_name__icontains=search) |
                    Q(manufacturer__icontains=search)
                )

            # Filter by category
            category = request.GET.get('category')
            if category:
                models = models.filter(category_id=category)

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(models, request)

            serializer = AssetModelSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Model numbers fetched successfully'
            )

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new model number"""
        try:
            data = parse_request_data(request)

            tenant, company = get_default_tenant_and_company()

            # Validate unique model_number per tenant
            model_number = data.get('model_number', '').strip()
            if not model_number:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Model Number is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            if AssetModel.objects.filter(
                tenant=tenant, model_number=model_number, deleted_at__isnull=True
            ).exists():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Model Number already exists',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            # Validate required fields
            if not data.get('category'):
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Category is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            is_new_vendor = data.get('is_new_vendor', False)
            new_vendor_name = data.get('new_vendor_name', '').strip()

            if is_new_vendor:
                if not new_vendor_name:
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': 'New Vendor Name is required',
                        'toast': 'true', 'type': 'error'
                    }, status=400)
                
                vendor, _ = Vendor.objects.get_or_create(
                    name=new_vendor_name, tenant=tenant,
                    defaults={
                        'vendor_type': 'General',
                        'contact_person': 'N/A',
                        'email': 'na@example.com',
                        'phone': '0000000000',
                        'address': 'Auto created'
                    }
                )
                data['oem_vendor'] = vendor.id

            if not data.get('oem_vendor'):
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'OEM / Vendor is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            # Set defaults
            if not data.get('model_name'):
                data['model_name'] = model_number
            if not data.get('manufacturer'):
                data['manufacturer'] = 'N/A'
            if not data.get('default_warranty_months'):
                data['default_warranty_months'] = 12

            serializer = AssetModelSerializer(data=data)

            if serializer.is_valid():
                model = serializer.save(
                    tenant=tenant,
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                return JsonResponse({
                    'result': AssetModelSerializer(model).data,
                    'status': True,
                    'message': 'Model Number created successfully',
                    'toast': 'true', 'type': 'success'
                }, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class ModelNumberMasterDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return AssetModel.objects.select_related(
                'category', 'oem_vendor'
            ).get(pk=pk, deleted_at__isnull=True)
        except AssetModel.DoesNotExist:
            return None

    def get(self, request, pk):
        """Retrieve model number"""
        model = self.get_object(pk)

        if not model:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Model Number not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        serializer = AssetModelSerializer(model)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Model Number retrieved successfully',
            'toast': 'false', 'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """Update model number"""
        model = self.get_object(pk)

        if not model:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Model Number not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            tenant, _ = get_default_tenant_and_company()

            is_new_vendor = data.get('is_new_vendor', False)
            new_vendor_name = data.get('new_vendor_name', '').strip()

            if is_new_vendor:
                if not new_vendor_name:
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': 'New Vendor Name is required',
                        'toast': 'true', 'type': 'error'
                    }, status=400)
                
                vendor, _ = Vendor.objects.get_or_create(
                    name=new_vendor_name, tenant=tenant,
                    defaults={
                        'vendor_type': 'General',
                        'contact_person': 'N/A',
                        'email': 'na@example.com',
                        'phone': '0000000000',
                        'address': 'Auto created'
                    }
                )
                data['oem_vendor'] = vendor.id

            # Check uniqueness on update
            model_number = data.get('model_number', '').strip()
            if model_number:
                existing = AssetModel.objects.filter(
                    tenant=tenant, model_number=model_number, deleted_at__isnull=True
                ).exclude(pk=pk)
                if existing.exists():
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': 'Model Number already exists',
                        'toast': 'true', 'type': 'error'
                    }, status=400)

            serializer = AssetModelSerializer(model, data=data, partial=True)

            if serializer.is_valid():
                model = serializer.save(updated_at=timezone.now())

                return JsonResponse({
                    'result': AssetModelSerializer(model).data,
                    'status': True,
                    'message': 'Model Number updated successfully',
                    'toast': 'true', 'type': 'success'
                }, status=200)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """Soft delete model number"""
        model = self.get_object(pk)

        if not model:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Model Number not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        model.deleted_at = timezone.now()
        model.is_active = False
        model.save(update_fields=['deleted_at', 'is_active'])

        return JsonResponse({
            'result': None, 'status': True,
            'message': 'Model Number deleted successfully',
            'toast': 'true', 'type': 'success'
        }, status=200)


# ================= LOCATION MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class LocationMasterListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """List all locations with search and pagination"""
        try:
            locations = Location.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('company').order_by('-id')

            # Search
            search = request.GET.get('search', '').strip()
            if search:
                locations = locations.filter(
                    Q(name__icontains=search) |
                    Q(building_name__icontains=search) |
                    Q(unit__icontains=search) |
                    Q(floor_number__icontains=search)
                )

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(locations, request)

            serializer = LocationSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Locations fetched successfully'
            )

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new location"""
        try:
            data = parse_request_data(request)

            tenant, company = get_default_tenant_and_company()

            # Validate required fields
            if not data.get('name', '').strip():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Location name is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            # Set company if not provided
            if not data.get('company'):
                data['company'] = company.id

            serializer = LocationSerializer(data=data)

            if serializer.is_valid():
                location = serializer.save(
                    tenant=tenant,
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                return JsonResponse({
                    'result': LocationSerializer(location).data,
                    'status': True,
                    'message': 'Location created successfully',
                    'toast': 'true', 'type': 'success'
                }, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class LocationMasterDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return Location.objects.select_related('company').get(
                pk=pk, deleted_at__isnull=True
            )
        except Location.DoesNotExist:
            return None

    def get(self, request, pk):
        """Retrieve location"""
        location = self.get_object(pk)

        if not location:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Location not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        serializer = LocationSerializer(location)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Location retrieved successfully',
            'toast': 'false', 'type': 'success'
        }, status=200)

    def put(self, request, pk):
        """Update location"""
        location = self.get_object(pk)

        if not location:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Location not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            serializer = LocationSerializer(location, data=data, partial=True)

            if serializer.is_valid():
                location = serializer.save(updated_at=timezone.now())

                return JsonResponse({
                    'result': LocationSerializer(location).data,
                    'status': True,
                    'message': 'Location updated successfully',
                    'toast': 'true', 'type': 'success'
                }, status=200)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """Soft delete location"""
        location = self.get_object(pk)

        if not location:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Location not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        location.deleted_at = timezone.now()
        location.is_active = False
        location.save(update_fields=['deleted_at', 'is_active'])

        return JsonResponse({
            'result': None, 'status': True,
            'message': 'Location deleted successfully',
            'toast': 'true', 'type': 'success'
        }, status=200)


# ================= DEPARTMENT MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class DepartmentMasterListCreateAPI(APIView):
    permission_classes = []
    authentication_classes = []
    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)

            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            admin_user = User.objects.filter(user_id=user_id).first()

            if not admin_user:
                return None, Response({"error": "Forbidden"}, status=403)
            return admin_user, None
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

    def get(self, request):
        """List all departments with search and pagination"""
        try:
            admin_user, error = self.get_admin_user(request)
            if error:
                return error
            tenant_id = admin_user.tenant_id

            departments = Department.objects.filter(
                is_active=True,tenant_id=tenant_id, deleted_at__isnull=True
            ).select_related('company').order_by('-id')

            search = request.GET.get('search', '').strip()
            if search:
                departments = departments.filter(
                    Q(name__icontains=search) |
                    Q(code__icontains=search)
                )

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(departments, request)

            serializer = DepartmentSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Departments fetched successfully'
            )

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new department"""
        try:
            admin_user, error = self.get_admin_user(request)
            if error:
                return error
            tenant_id= admin_user.tenant_id
            data = parse_request_data(request)

            tenant, company = get_default_tenant_and_company()

            if not data.get('name', '').strip():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Department name is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            if not data.get('code'):
                data['code'] = data['name'][:5].upper()
            if not data.get('company'):
                data['company'] = company.id

            serializer = DepartmentSerializer(data=data)

            if serializer.is_valid():
                dept = serializer.save(
                    tenant_id=tenant_id,
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                return JsonResponse({
                    'result': DepartmentSerializer(dept).data,
                    'status': True,
                    'message': 'Department created successfully',
                    'toast': 'true', 'type': 'success'
                }, status=201)
                
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class DepartmentMasterDetailAPI(APIView):
    permission_classes = []
    authentication_classes = []
    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            decoded = AccessToken(token)

            user_id = decoded.get("user_id") or decoded.get("admin_user_id")

            admin_user = User.objects.filter(user_id=user_id).first()

            if not admin_user:
                return None, Response({"error": "Forbidden"}, status=403)
            return admin_user, None
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)
    def get_object(self, pk,admin_user):
        try:
            return Department.objects.select_related('company').get(
                pk=pk, tenant_id= admin_user.tenant_id, deleted_at__isnull=True
            )
        except Department.DoesNotExist:
            return None

    def get(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        tenant_id = admin_user.tenant_id
        dept = self.get_object(pk, admin_user)
        if not dept:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Department not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        return JsonResponse({
            'result': DepartmentSerializer(dept).data,
            'status': True,
            'message': 'Department retrieved successfully',
            'toast': 'false', 'type': 'success'
        }, status=200)
     

    def put(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        dept = self.get_object(pk, admin_user)
        if not dept:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Department not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)
            serializer = DepartmentSerializer(dept, data=data, partial=True)

            if serializer.is_valid():
                dept = serializer.save(updated_at=timezone.now())
                return JsonResponse({
                    'result': DepartmentSerializer(dept).data,
                    'status': True,
                    'message': 'Department updated successfully',
                    'toast': 'true', 'type': 'success'
                }, status=200)
                
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        dept = self.get_object(pk, admin_user)
        if not dept:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Department not found',
                'toast': 'true', 'type': 'error'
            }, status=404)

        dept.deleted_at = timezone.now()
        dept.is_active = False
        dept.save(update_fields=['deleted_at', 'is_active'])

        return JsonResponse({
            'result': None, 'status': True,
            'message': 'Department deleted successfully',
            'toast': 'true', 'type': 'success'
        }, status=200)


# ================= BULK UPLOAD: MODEL NUMBER MASTER =================

@method_decorator(csrf_exempt, name='dispatch')
class ModelNumberBulkUploadAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def _parse_rows(self, file):
        """Parse CSV or Excel file into row dicts"""
        filename = file.name.lower()
        rows = []

        if filename.endswith('.csv'):
            decoded = file.read().decode('utf-8-sig')
            reader = csv.DictReader(io.StringIO(decoded))
            for row in reader:
                rows.append({k.strip().lower().replace(' ', '_'): v.strip() for k, v in row.items() if k})

        elif filename.endswith(('.xlsx', '.xls')):
            if openpyxl is None:
                raise Exception('openpyxl is required for Excel uploads. Install via: pip install openpyxl')

            wb = openpyxl.load_workbook(file, data_only=True)
            ws = wb.active
            headers = []
            for cell in ws[1]:
                val = str(cell.value or '').strip().lower().replace(' ', '_')
                headers.append(val)

            for row in ws.iter_rows(min_row=2, values_only=True):
                row_dict = {}
                for i, val in enumerate(row):
                    if i < len(headers) and headers[i]:
                        row_dict[headers[i]] = str(val).strip() if val is not None else ''
                if any(row_dict.values()):
                    rows.append(row_dict)
        else:
            raise Exception('Unsupported file format. Use CSV or Excel (.xlsx)')

        return rows

    def post(self, request):
        """Bulk upload model numbers from CSV or Excel"""
        try:
            file = request.FILES.get('file')
            if not file:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No file provided', 'toast': 'true', 'type': 'error'
                }, status=400)

            rows = self._parse_rows(file)

            if not rows:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No data rows found', 'toast': 'true', 'type': 'error'
                }, status=400)

            tenant, company = get_default_tenant_and_company()

            success_count = 0
            error_rows = []

            for idx, row in enumerate(rows, start=2):
                try:
                    model_number = row.get('model_number', '').strip()
                    if not model_number:
                        error_rows.append({'row': idx, 'error': 'Model Number is required'})
                        continue

                    # Check uniqueness
                    if AssetModel.objects.filter(
                        tenant=tenant, model_number=model_number, deleted_at__isnull=True
                    ).exists():
                        error_rows.append({'row': idx, 'error': f'Model Number {model_number} already exists'})
                        continue

                    # Get or create category
                    category_name = row.get('category', '').strip()
                    category = None
                    if category_name:
                        category, _ = AssetCategory.objects.get_or_create(
                            name=category_name, tenant=tenant,
                            defaults={
                                'code': category_name[:5].upper(),
                                'category_type': 'General',
                                'depreciation_method': 'Straight Line',
                                'default_depreciation_rate': 10,
                                'useful_life_years': 5,
                                'salvage_value': 0
                            }
                        )

                    # Get or create vendor
                    vendor_name = row.get('oem_vendor', '') or row.get('vendor', '')
                    vendor_name = vendor_name.strip()
                    vendor = None
                    if vendor_name:
                        vendor, _ = Vendor.objects.get_or_create(
                            name=vendor_name, tenant=tenant,
                            defaults={
                                'vendor_type': 'General',
                                'contact_person': 'N/A',
                                'email': 'na@example.com',
                                'phone': '0000000000',
                                'address': 'Auto created'
                            }
                        )

                    if not category:
                        error_rows.append({'row': idx, 'error': 'Category is required'})
                        continue
                    if not vendor:
                        error_rows.append({'row': idx, 'error': 'OEM/Vendor is required'})
                        continue

                    def safe_int(val, default=0):
                        try:
                            return int(float(val)) if val else default
                        except (ValueError, TypeError):
                            return default

                    AssetModel.objects.create(
                        tenant=tenant,
                        model_number=model_number,
                        model_name=row.get('model_name', '') or model_number,
                        asset_name=row.get('asset_name', ''),
                        category=category,
                        oem_vendor=vendor,
                        manufacturer=row.get('manufacturer', '') or 'N/A',
                        default_warranty_months=safe_int(row.get('default_warranty_months'), 12),
                        description=row.get('description', ''),
                        is_active=True
                    )
                    success_count += 1

                except Exception as row_err:
                    error_rows.append({'row': idx, 'error': str(row_err)})

            return JsonResponse({
                'result': {
                    'total_rows': len(rows),
                    'success_count': success_count,
                    'error_count': len(error_rows),
                    'errors': error_rows
                },
                'status': True,
                'message': f'{success_count} model(s) uploaded successfully. {len(error_rows)} error(s).',
                'toast': 'true',
                'type': 'success' if success_count > 0 else 'error'
            }, status=201 if success_count > 0 else 400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


# ================= BULK UPLOAD: LOCATION MASTER =================

@method_decorator(csrf_exempt, name='dispatch')
class LocationBulkUploadAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def _parse_rows(self, file):
        """Parse CSV or Excel file into row dicts"""
        filename = file.name.lower()
        rows = []

        if filename.endswith('.csv'):
            decoded = file.read().decode('utf-8-sig')
            reader = csv.DictReader(io.StringIO(decoded))
            for row in reader:
                rows.append({k.strip().lower().replace(' ', '_'): v.strip() for k, v in row.items() if k})

        elif filename.endswith(('.xlsx', '.xls')):
            if openpyxl is None:
                raise Exception('openpyxl is required for Excel uploads')

            wb = openpyxl.load_workbook(file, data_only=True)
            ws = wb.active
            headers = []
            for cell in ws[1]:
                val = str(cell.value or '').strip().lower().replace(' ', '_')
                headers.append(val)

            for row in ws.iter_rows(min_row=2, values_only=True):
                row_dict = {}
                for i, val in enumerate(row):
                    if i < len(headers) and headers[i]:
                        row_dict[headers[i]] = str(val).strip() if val is not None else ''
                if any(row_dict.values()):
                    rows.append(row_dict)
        else:
            raise Exception('Unsupported file format. Use CSV or Excel (.xlsx)')

        return rows

    def post(self, request):
        """Bulk upload locations from CSV or Excel"""
        try:
            file = request.FILES.get('file')
            if not file:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No file provided', 'toast': 'true', 'type': 'error'
                }, status=400)

            rows = self._parse_rows(file)

            if not rows:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No data rows found', 'toast': 'true', 'type': 'error'
                }, status=400)

            tenant, company = get_default_tenant_and_company()

            success_count = 0
            error_rows = []

            for idx, row in enumerate(rows, start=2):
                try:
                    name = row.get('name', '') or row.get('location', '')
                    name = name.strip()
                    if not name:
                        error_rows.append({'row': idx, 'error': 'Location name is required'})
                        continue

                    Location.objects.create(
                        tenant=tenant,
                        company=company,
                        name=name,
                        building_name=row.get('building_name', ''),
                        floor_number=row.get('floor_number', '') or row.get('floor', ''),
                        room_number=row.get('room_number', ''),
                        unit=row.get('unit', ''),
                        line=row.get('line', ''),
                        office=row.get('office', ''),
                        utility=row.get('utility', ''),
                        address=row.get('address', ''),
                        is_active=True
                    )
                    success_count += 1

                except Exception as row_err:
                    error_rows.append({'row': idx, 'error': str(row_err)})

            return JsonResponse({
                'result': {
                    'total_rows': len(rows),
                    'success_count': success_count,
                    'error_count': len(error_rows),
                    'errors': error_rows
                },
                'status': True,
                'message': f'{success_count} location(s) uploaded successfully. {len(error_rows)} error(s).',
                'toast': 'true',
                'type': 'success' if success_count > 0 else 'error'
            }, status=201 if success_count > 0 else 400)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


# ================= HELPER: ACTIVITY LOG =================

def log_activity(tenant, user, action, module, record_id=None, data_before=None, data_after=None, description=None):
    """Helper to create activity log entries"""
    try:
        ActivityLog.objects.create(
            tenant=tenant,
            user=user or 'system',
            action=action,
            module=module,
            record_id=record_id,
            data_before=data_before,
            data_after=data_after,
            description=description
        )
    except Exception:
        pass  # Don't let logging break the main flow


# ================= AMC CONTRACT MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class AMCContractListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            contracts = AMCContract.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('vendor').order_by('-id')

            search = request.GET.get('search', '').strip()
            if search:
                contracts = contracts.filter(
                    Q(contract_number__icontains=search) |
                    Q(status__icontains=search)
                )

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(contracts, request)
            serializer = AMCContractSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='AMC Contracts fetched successfully'
            )
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        try:
            data = parse_request_data(request)
            tenant, company = get_default_tenant_and_company()

            contract_number = data.get('contract_number', '').strip()
            if not contract_number:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Contract Number is required',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            if AMCContract.objects.filter(
                tenant=tenant, contract_number=contract_number, deleted_at__isnull=True
            ).exists():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Contract Number already exists',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            serializer = AMCContractSerializer(data=data)
            if serializer.is_valid():
                obj = serializer.save(tenant=tenant, created_at=timezone.now(), updated_at=timezone.now())
                log_activity(tenant, 'admin', 'CREATE', 'AMC Contract', obj.id,
                             data_after=AMCContractSerializer(obj).data)
                return JsonResponse({
                    'result': AMCContractSerializer(obj).data,
                    'status': True,
                    'message': 'AMC Contract created successfully',
                    'toast': 'true', 'type': 'success'
                }, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true', 'type': 'error'
                }, status=400)
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AMCContractDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return AMCContract.objects.select_related('vendor').get(pk=pk, deleted_at__isnull=True)
        except AMCContract.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract not found', 'toast': 'true', 'type': 'error'}, status=404)
        return JsonResponse({'result': AMCContractSerializer(obj).data, 'status': True, 'message': 'AMC Contract retrieved', 'toast': 'false', 'type': 'success'}, status=200)

    def put(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract not found', 'toast': 'true', 'type': 'error'}, status=404)
        try:
            data = parse_request_data(request)
            before_data = AMCContractSerializer(obj).data
            serializer = AMCContractSerializer(obj, data=data, partial=True)
            if serializer.is_valid():
                obj = serializer.save(updated_at=timezone.now())
                log_activity(obj.tenant, 'admin', 'UPDATE', 'AMC Contract', obj.id,
                             data_before=before_data, data_after=AMCContractSerializer(obj).data)
                return JsonResponse({'result': AMCContractSerializer(obj).data, 'status': True, 'message': 'AMC Contract updated', 'toast': 'true', 'type': 'success'}, status=200)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)

    def delete(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract not found', 'toast': 'true', 'type': 'error'}, status=404)
        log_activity(obj.tenant, 'admin', 'DELETE', 'AMC Contract', obj.id,
                     data_before=AMCContractSerializer(obj).data)
        obj.deleted_at = timezone.now()
        obj.is_active = False
        obj.save(update_fields=['deleted_at', 'is_active'])
        return JsonResponse({'result': None, 'status': True, 'message': 'AMC Contract deleted', 'toast': 'true', 'type': 'success'}, status=200)


# ================= AMC MACHINE MAPPING CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class AMCMachineMappingListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            mappings = AMCMachineMapping.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('amc_contract', 'asset').order_by('-id')

            search = request.GET.get('search', '').strip()
            if search:
                mappings = mappings.filter(
                    Q(serial_number__icontains=search) |
                    Q(amc_contract__contract_number__icontains=search)
                )

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(mappings, request)
            serializer = AMCMachineMappingSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='AMC Mappings fetched successfully'
            )
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        try:
            data = parse_request_data(request)
            tenant, company = get_default_tenant_and_company()

            serial_number = data.get('serial_number', '').strip()
            amc_contract_id = data.get('amc_contract')

            if not serial_number:
                return JsonResponse({'result': None, 'status': False, 'message': 'Serial Number is required', 'toast': 'true', 'type': 'error'}, status=400)
            if not amc_contract_id:
                return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract is required', 'toast': 'true', 'type': 'error'}, status=400)

            # Find asset by serial number (Optional at this stage)
            asset = Asset.objects.filter(serial_number=serial_number, deleted_at__isnull=True).first()
            
            # Validate AMC contract is active
            try:
                amc = AMCContract.objects.get(pk=amc_contract_id, deleted_at__isnull=True)
            except AMCContract.DoesNotExist:
                return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract not found', 'toast': 'true', 'type': 'error'}, status=400)

            if amc.status != 'Active':
                return JsonResponse({'result': None, 'status': False, 'message': 'AMC Contract is not active', 'toast': 'true', 'type': 'error'}, status=400)

            # Check one active AMC per machine serial mapping
            existing = AMCMachineMapping.objects.filter(
                tenant=tenant, serial_number=serial_number, is_active=True, deleted_at__isnull=True
            ).exclude(amc_contract=amc)
            if existing.exists():
                return JsonResponse({'result': None, 'status': False, 'message': 'This machine already has an active AMC mapping', 'toast': 'true', 'type': 'error'}, status=400)

            if asset:
                data['asset'] = asset.id
            else:
                data['asset'] = None
            serializer = AMCMachineMappingSerializer(data=data)
            if serializer.is_valid():
                obj = serializer.save(tenant=tenant, serial_number=serial_number, created_at=timezone.now(), updated_at=timezone.now())
                log_activity(tenant, 'admin', 'CREATE', 'AMC Mapping', obj.id,
                             data_after=AMCMachineMappingSerializer(obj).data)
                return JsonResponse({'result': AMCMachineMappingSerializer(obj).data, 'status': True, 'message': 'AMC Mapping created', 'toast': 'true', 'type': 'success'}, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AMCMachineMappingDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk):
        try:
            obj = AMCMachineMapping.objects.get(pk=pk, deleted_at__isnull=True)
        except AMCMachineMapping.DoesNotExist:
            return JsonResponse({'result': None, 'status': False, 'message': 'Mapping not found', 'toast': 'true', 'type': 'error'}, status=404)
        log_activity(obj.tenant, 'admin', 'DELETE', 'AMC Mapping', obj.id)
        obj.deleted_at = timezone.now()
        obj.is_active = False
        obj.save(update_fields=['deleted_at', 'is_active'])
        return JsonResponse({'result': None, 'status': True, 'message': 'Mapping deleted', 'toast': 'true', 'type': 'success'}, status=200)


# ================= AMC LOOKUP BY SERIAL NUMBER =================

@method_decorator(csrf_exempt, name='dispatch')
class AMCLookupBySerialAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        serial = request.GET.get('serial_number', '').strip()
        if not serial:
            return JsonResponse({'result': None, 'status': False, 'message': 'Serial number required'}, status=400)

        mapping = AMCMachineMapping.objects.filter(
            serial_number=serial, is_active=True, deleted_at__isnull=True,
            amc_contract__status='Active', amc_contract__deleted_at__isnull=True
        ).select_related('amc_contract').first()

        if mapping:
            return JsonResponse({
                'result': {
                    'amc_contract_id': mapping.amc_contract.id,
                    'contract_number': mapping.amc_contract.contract_number,
                    'status': mapping.amc_contract.status
                },
                'status': True,
                'message': 'AMC found'
            }, status=200)
        else:
            return JsonResponse({'result': None, 'status': True, 'message': 'No active AMC found for this serial number'}, status=200)


# ================= DEPRECIATION MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class DepreciationMasterListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            items = DepreciationMaster.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).order_by('-id')

            search = request.GET.get('search', '').strip()
            if search:
                items = items.filter(Q(method__icontains=search))

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(items, request)
            serializer = DepreciationMasterSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Depreciation methods fetched successfully'
            )
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)

    def post(self, request):
        try:
            data = parse_request_data(request)
            tenant, company = get_default_tenant_and_company()

            method = data.get('method', '').strip()
            if not method:
                return JsonResponse({'result': None, 'status': False, 'message': 'Method is required', 'toast': 'true', 'type': 'error'}, status=400)

            if DepreciationMaster.objects.filter(tenant=tenant, method=method, deleted_at__isnull=True).exists():
                return JsonResponse({'result': None, 'status': False, 'message': 'Depreciation method already exists', 'toast': 'true', 'type': 'error'}, status=400)

            serializer = DepreciationMasterSerializer(data=data)
            if serializer.is_valid():
                obj = serializer.save(tenant=tenant, created_at=timezone.now(), updated_at=timezone.now())
                log_activity(tenant, 'admin', 'CREATE', 'Depreciation Master', obj.id,
                             data_after=DepreciationMasterSerializer(obj).data)
                return JsonResponse({'result': DepreciationMasterSerializer(obj).data, 'status': True, 'message': 'Depreciation method created', 'toast': 'true', 'type': 'success'}, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class DepreciationMasterDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return DepreciationMaster.objects.get(pk=pk, deleted_at__isnull=True)
        except DepreciationMaster.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        return JsonResponse({'result': DepreciationMasterSerializer(obj).data, 'status': True, 'message': 'Retrieved', 'toast': 'false', 'type': 'success'}, status=200)

    def put(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        try:
            data = parse_request_data(request)
            before_data = DepreciationMasterSerializer(obj).data
            serializer = DepreciationMasterSerializer(obj, data=data, partial=True)
            if serializer.is_valid():
                obj = serializer.save(updated_at=timezone.now())
                log_activity(obj.tenant, 'admin', 'UPDATE', 'Depreciation Master', obj.id,
                             data_before=before_data, data_after=DepreciationMasterSerializer(obj).data)
                return JsonResponse({'result': DepreciationMasterSerializer(obj).data, 'status': True, 'message': 'Updated', 'toast': 'true', 'type': 'success'}, status=200)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)

    def delete(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        log_activity(obj.tenant, 'admin', 'DELETE', 'Depreciation Master', obj.id)
        obj.deleted_at = timezone.now()
        obj.is_active = False
        obj.save(update_fields=['deleted_at', 'is_active'])
        return JsonResponse({'result': None, 'status': True, 'message': 'Deleted', 'toast': 'true', 'type': 'success'}, status=200)


# ================= CATEGORY MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class CategoryMasterListCreateAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            categories = AssetCategory.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).order_by('-id')

            search = request.GET.get('search', '').strip()
            if search:
                categories = categories.filter(
                    Q(name__icontains=search) | Q(code__icontains=search)
                )

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(categories, request)
            serializer = AssetCategorySerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Categories fetched successfully'
            )
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)

    def post(self, request):
        try:
            data = parse_request_data(request)
            tenant, company = get_default_tenant_and_company()

            name = data.get('name', '').strip()
            if not name:
                return JsonResponse({'result': None, 'status': False, 'message': 'Category name is required', 'toast': 'true', 'type': 'error'}, status=400)

            if not data.get('code'):
                data['code'] = name[:5].upper()

            serializer = AssetCategorySerializer(data=data)
            if serializer.is_valid():
                obj = serializer.save(tenant=tenant, created_at=timezone.now(), updated_at=timezone.now())
                log_activity(tenant, 'admin', 'CREATE', 'Category', obj.id,
                             data_after=AssetCategorySerializer(obj).data)
                return JsonResponse({'result': AssetCategorySerializer(obj).data, 'status': True, 'message': 'Category created', 'toast': 'true', 'type': 'success'}, status=201)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class CategoryMasterDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return AssetCategory.objects.get(pk=pk, deleted_at__isnull=True)
        except AssetCategory.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        return JsonResponse({'result': AssetCategorySerializer(obj).data, 'status': True, 'message': 'Retrieved', 'toast': 'false', 'type': 'success'}, status=200)

    def put(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        try:
            data = parse_request_data(request)
            before_data = AssetCategorySerializer(obj).data
            serializer = AssetCategorySerializer(obj, data=data, partial=True)
            if serializer.is_valid():
                obj = serializer.save(updated_at=timezone.now())
                log_activity(obj.tenant, 'admin', 'UPDATE', 'Category', obj.id,
                             data_before=before_data, data_after=AssetCategorySerializer(obj).data)
                return JsonResponse({'result': AssetCategorySerializer(obj).data, 'status': True, 'message': 'Updated', 'toast': 'true', 'type': 'success'}, status=200)
            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                return JsonResponse({'result': None, 'status': False, 'message': ' | '.join(error_messages), 'toast': 'true', 'type': 'error'}, status=400)
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)

    def delete(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return JsonResponse({'result': None, 'status': False, 'message': 'Not found', 'toast': 'true', 'type': 'error'}, status=404)
        log_activity(obj.tenant, 'admin', 'DELETE', 'Category', obj.id)
        obj.deleted_at = timezone.now()
        obj.is_active = False
        obj.save(update_fields=['deleted_at', 'is_active'])
        return JsonResponse({'result': None, 'status': True, 'message': 'Deleted', 'toast': 'true', 'type': 'success'}, status=200)


# ================= ACTIVITY LOG API =================

@method_decorator(csrf_exempt, name='dispatch')
class ActivityLogListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            logs = ActivityLog.objects.all().order_by('-timestamp')

            search = request.GET.get('search', '').strip()
            if search:
                logs = logs.filter(
                    Q(module__icontains=search) |
                    Q(action__icontains=search) |
                    Q(user__icontains=search)
                )

            module_filter = request.GET.get('module', '').strip()
            if module_filter:
                logs = logs.filter(module=module_filter)

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(logs, request)
            serializer = ActivityLogSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Activity logs fetched successfully'
            )
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e), 'toast': 'true', 'type': 'error'}, status=400)
