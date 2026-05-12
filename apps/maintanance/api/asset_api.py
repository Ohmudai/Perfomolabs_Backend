import json
import os
import io
import csv
import uuid
import bcrypt
import uuid
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from rest_framework.response import Response
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.db.models import Q
from django.conf import settings
from rest_framework_simplejwt.tokens import AccessToken
from core.models import User
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.services.password_service import PasswordService
from apps.client_user.models.Common import company
from apps.client_user.paginators.common.pagination import MasterPagination
from core.models import ( Department, Company, Tenant , Role)
from core.models.user.users import User
from django.core.mail import send_mail
from core.models.auth.password_reset_token import PasswordResetToken

from django.conf import settings
from apps.maintanance.models import (
    Asset, AssetCategory, AssetModel, Vendor, Location,
    AssetDocument, NumberSequence, DepreciationRecord
)
# from apps.maintanance.serializers.asset_serializer import (
#     AssetSerializer, AssetListSerializer, AssetCategorySerializer,
#     AssetModelSerializer, VendorSerializer, LocationSerializer,
#     DepartmentSerializer, UserSerializer, AssetDocumentSerializer,
#     DepreciationRecordSerializer
# )
from core.serializers.user_auth_serializer import( DepartmentSerializer, UserSerializer )

from apps.maintanance.serializers.asset_serializer import (
    AssetSerializer, AssetListSerializer, AssetCategorySerializer,
    AssetModelSerializer, VendorSerializer, LocationSerializer,
    AssetDocumentSerializer,
    DepreciationRecordSerializer
)

try:
    from apps.client_user.models.fabric.fab_po_list import FabPoList
except ImportError:
    FabPoList = None

try:
    import openpyxl
except ImportError:
    openpyxl = None


def get_or_create_category(name, tenant):
    if not name:
        return None
    name_str = str(name)
    existing = AssetCategory.objects.filter(name=name_str, tenant=tenant).first()
    if existing:
        return existing
        
    return AssetCategory.objects.create(
        name=name_str,
        tenant=tenant,
        code=name_str[:5].upper(),
        category_type="General",
        depreciation_method="Straight Line",
        default_depreciation_rate=10,
        useful_life_years=5,
        salvage_value=0
    )


def get_or_create_vendor(name, tenant):
    if not name:
        return None
    name_str = str(name)
    existing = Vendor.objects.filter(name=name_str, tenant=tenant).first()
    if existing:
        return existing
        
    return Vendor.objects.create(
        name=name_str,
        tenant=tenant,
        vendor_type="General",
        contact_person="N/A",
        email="na@example.com",
        phone="0000000000",
        address="Auto created"
    )


def get_or_create_location(name, tenant, company):
    if not name:
        return None
    name_str = str(name)
    existing = Location.objects.filter(name=name_str, tenant=tenant).first()
    if existing:
        return existing
        
    return Location.objects.create(
        name=name_str,
        tenant=tenant,
        company=company,
        address="Auto created"
    )


def get_or_create_department(name, tenant, company):
    if not name:
        return None
    name_str = str(name)
    existing = Department.objects.filter(name=name_str, tenant=tenant).first()
    if existing:
        return existing
        
    return Department.objects.create(
        name=name_str,
        tenant=tenant,
        company=company,
        code=name_str[:5].upper()
    )


def get_or_create_model(name, tenant, category):
    if not name:
        return None
    name_str = str(name)
    existing = AssetModel.objects.filter(model_name=name_str, tenant=tenant).first()
    if existing:
        return existing
        
    return AssetModel.objects.create(
        model_name=name_str,
        tenant=tenant,
        category=category,
        model_number=name_str,
        manufacturer="Unknown",
        default_warranty_months=12
    )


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


# ================= ASSET CRUD APIs =================

@method_decorator(csrf_exempt, name='dispatch')
class AssetListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def _generate_asset_tag(self, category_id):
        category_code = 'GEN'
        if category_id:
            try:
                category = AssetCategory.objects.get(pk=category_id)
                if category.code:
                    category_code = category.code.upper()[:5]
            except AssetCategory.DoesNotExist:
                pass
        
        seq_name = f"asset_tag_{category_code}"
        seq, _ = NumberSequence.objects.get_or_create(
            name=seq_name,
            defaults={'prefix': f'AST-{category_code}-', 'current_number': 0}
        )
        seq.current_number += 1
        seq.save(update_fields=['current_number'])
        return f"AST-{category_code}-{seq.current_number:05d}"

    def _generate_qr_code(self, asset):
        return f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={asset.asset_tag}"

    def _calculate_depreciation(self, asset):
        if not asset.purchase_price or not asset.purchase_date:
            return

        purchase_price = float(asset.purchase_price)
        salvage_value = float(asset.salvage_value or 0)
        useful_life = int(asset.useful_life or 1)
        rate = float(asset.depreciation_rate or 0)
        method = asset.depreciation_method or 'Straight Line'

        DepreciationRecord.objects.filter(asset=asset).delete()

        today = date.today()
        current_date = asset.purchase_date
        book_value = purchase_price
        accumulated = 0
        records = []

        while current_date < today and book_value > salvage_value:
            period_start = current_date
            period_end = current_date + relativedelta(months=1) - timedelta(days=1)

            if method == 'Straight Line':
                annual_dep = (purchase_price - salvage_value) / useful_life
                monthly_dep = annual_dep / 12
            else:
                monthly_dep = book_value * (rate / 100) / 12

            if book_value - monthly_dep < salvage_value:
                monthly_dep = max(book_value - salvage_value, 0)

            accumulated += monthly_dep
            book_value -= monthly_dep

            record = DepreciationRecord(
                tenant_id=asset.tenant_id,
                asset=asset,
                period_start=period_start,
                period_end=period_end,
                depreciation_amount=round(monthly_dep, 2),
                accumulated_depreciation=round(accumulated, 2),
                book_value=round(book_value, 2),
                method=method,
                rate=rate
            )
            records.append(record)

            current_date = current_date + relativedelta(months=1)

        if records:
            DepreciationRecord.objects.bulk_create(records)

        asset.accumulated_depreciation = round(accumulated, 2)
        asset.current_value = round(book_value, 2)
        asset.save(update_fields=['accumulated_depreciation', 'current_value'])

    def get(self, request):
        """List all assets with search and filters"""
        try:
            assets = Asset.objects.filter(
                deleted_at__isnull=True
            ).select_related(
                'category', 'model', 'vendor', 'location',
                'department', 'assigned_user'
            ).order_by('-id')

            # Search
            search = request.GET.get('search', '').strip()
            if search:
                assets = assets.filter(
                    Q(asset_tag__icontains=search) |
                    Q(serial_number__icontains=search) |
                    Q(name__icontains=search)
                )

            # Filters
            if request.GET.get('category'):
                assets = assets.filter(category_id=request.GET.get('category'))

            if request.GET.get('status'):
                assets = assets.filter(status=request.GET.get('status'))

            if request.GET.get('location'):
                assets = assets.filter(location_id=request.GET.get('location'))

            if request.GET.get('department'):
                assets = assets.filter(department_id=request.GET.get('department'))

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(assets, request)

            serializer = AssetListSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Assets fetched successfully'
            )

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new asset"""
        try:
            data = parse_request_data(request)

            tenant = Tenant.objects.first()
            if not tenant:
                tenant = Tenant.objects.create(
                    name="Default Tenant",
                    subdomain="default"
                )

            company = Company.objects.filter(tenant=tenant).first()

            if not company:
                company = Company.objects.create(
                    tenant=tenant,
                    name="Default Company",
                    company_type="Private",
                    code="DEF",
                    address="Test Address",
                    phone="0000000000",
                    email="test@test.com"
   )

            # Convert TEXT → FK
            category_obj = get_or_create_category(data.get('category'), tenant)
            vendor_obj = get_or_create_vendor(data.get('vendor'), tenant)
            location_obj = get_or_create_location(data.get('location'), tenant, company)
            department_obj = get_or_create_department(data.get('department'), tenant, company)
            model_obj = get_or_create_model(data.get('model'), tenant, category_obj)

            # Replace values with IDs
            data['category'] = category_obj.id if category_obj else None
            data['vendor'] = vendor_obj.id if vendor_obj else None
            data['location'] = location_obj.id if location_obj else None
            data['department'] = department_obj.id if department_obj else None
            data['model'] = model_obj.id if model_obj else None

            print("REQUEST DATA:", data)

            serializer = AssetSerializer(data=data)

            if not serializer.is_valid():
                print("VALIDATION ERROR:", serializer.errors)

                return JsonResponse({
                    'result': serializer.errors,   
                    'status': False,
                    'message': 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

            # Generate asset tag
            category_id = data.get('category')
            asset_tag = self._generate_asset_tag(category_id)

            asset = serializer.save(
                tenant=tenant,
                asset_tag=asset_tag,
                created_at=timezone.now(),
                updated_at=timezone.now()
            )

            # Generate QR
            qr_path = self._generate_qr_code(asset)
            if qr_path:
                asset.qr_code = qr_path
                asset.save(update_fields=['qr_code'])

            # Depreciation
            self._calculate_depreciation(asset)

            return JsonResponse({
                'result': AssetSerializer(asset).data,
                'status': True,
                'message': 'Asset created successfully',
                'toast': 'true',
                'type': 'success'
            }, status=201)

        except Exception as e:
            print("SERVER ERROR:", str(e))  

            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return Asset.objects.select_related(
                'category', 'model', 'vendor', 'location',
                'department', 'assigned_user'
            ).prefetch_related(
                'assetdocument_set', 'assetmovement_set', 'depreciation_records'
            ).get(pk=pk, deleted_at__isnull=True)
        except Asset.DoesNotExist:
            return None

    def get(self, request, pk):
        asset = self.get_object(pk)

        if not asset:
            return JsonResponse({
            'result': None,
            'status': False,
            'message': 'Asset not found',
            'toast': 'true',
            'type': 'error'
            }, status=404)

        serializer = AssetSerializer(asset)

        return JsonResponse({
        'result': serializer.data,   
        'status': True,
        'message': 'Asset retrieved successfully',
        'toast': 'false',
        'type': 'success'
    }, status=200)

    def put(self, request, pk):
        """Update asset"""
        asset = self.get_object(pk)

        if not asset:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Asset not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        try:
            data = parse_request_data(request)

            
            for key, value in data.items():
                if value == "":
                    data[key] = None

            
            tenant = Tenant.objects.first()

            if not tenant:
                tenant = Tenant.objects.create(
                    name="Default Tenant",
                    subdomain="default"
                )

            company = Company.objects.filter(tenant=tenant).first()

            if not company:
                company = Company.objects.create(
                    tenant=tenant,
                    name="Default Company",
                    company_type="Private",
                    code="DEF",
                    address="Test Address",
                    phone="0000000000",
                    email="test@test.com"
                )

            # Convert TEXT → FK
            category_obj = get_or_create_category(data.get('category'), tenant)
            vendor_obj = get_or_create_vendor(data.get('vendor'), tenant)
            location_obj = get_or_create_location(data.get('location'), tenant, company)
            department_obj = get_or_create_department(data.get('department'), tenant, company)
            model_obj = get_or_create_model(data.get('model'), tenant, category_obj)

            data['category'] = category_obj.id if category_obj else None
            data['vendor'] = vendor_obj.id if vendor_obj else None
            data['location'] = location_obj.id if location_obj else None
            data['department'] = department_obj.id if department_obj else None
            data['model'] = model_obj.id if model_obj else None

        
            serializer = AssetSerializer(asset, data=data, partial=True)

            if serializer.is_valid():
                asset = serializer.save(updated_at=timezone.now())

                # Recalculate depreciation
                AssetListCreateAPI()._calculate_depreciation(asset)

                return JsonResponse({
                    'result': AssetSerializer(asset).data,
                    'status': True,
                    'message': 'Asset updated successfully',
                    'toast': 'true',
                    'type': 'success'
                }, status=200)

            else:
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))

                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed',
                    'toast': 'true',
                    'type': 'error'
                }, status=400)

        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e),
                'toast': 'true',
                'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        """Soft delete asset"""
        asset = self.get_object(pk)

        if not asset:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Asset not found',
                'toast': 'true',
                'type': 'error'
            }, status=404)

        asset.deleted_at = timezone.now()
        asset.save(update_fields=['deleted_at'])

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Asset deleted successfully',
            'toast': 'true',
            'type': 'success'
        }, status=200)


# ================= SUPPORTING APIs =================

@method_decorator(csrf_exempt, name='dispatch')
class AssetCategoryListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            categories = AssetCategory.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).order_by('name')
            serializer = AssetCategorySerializer(categories, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Categories fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetModelListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            models = AssetModel.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('category').order_by('model_name')

            category = request.GET.get('category')
            if category:
                models = models.filter(category_id=category)

            serializer = AssetModelSerializer(models, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Models fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class VendorListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            vendors = Vendor.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).order_by('name')
            serializer = VendorSerializer(vendors, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Vendors fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class LocationListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            locations = Location.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('company').order_by('name')

            company = request.GET.get('company')
            if company:
                locations = locations.filter(company_id=company)

            serializer = LocationSerializer(locations, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Locations fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class DepartmentListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            departments = Department.objects.filter(
                is_active=True, deleted_at__isnull=True
            ).select_related('company').order_by('name')
            serializer = DepartmentSerializer(departments, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Departments fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
           
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class UserListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            users = User.objects.filter(
                deleted_at__isnull=True
            ).order_by('first_name')
            serializer = UserSerializer(users, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Users fetched successfully',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)



# ================= USER MASTER CRUD =================

@method_decorator(csrf_exempt, name='dispatch')
class UserMasterListCreateAPI(APIView):
    """
    Full CRUD for User Master.
    GET  api/user-master/        → list all users (paginated + searchable)
    POST api/user-master/        → create new user
    """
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
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        tenant_id = admin_user.tenant_id
        try:
            users = User.objects.filter( tenant_id= tenant_id,
                deleted_at__isnull=True
            ).order_by('first_name', 'last_name')

            search = request.GET.get('search', '').strip()
            if search:
                from django.db.models import Q
                users = users.filter(
                    Q(first_name__icontains=search) |
                    Q(last_name__icontains=search) |
                    Q(email__icontains=search)
                )

            from apps.client_user.paginators.common.pagination import MasterPagination
            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(users, request)
            serializer = UserSerializer(result_page, many=True)

            return paginator.get_paginated_response(
                serializer.data, message='Users fetched successfully'
            )
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new user. Requires: first_name, email. Optional: last_name, phone_number."""
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        tenant_id = admin_user.tenant_id
        company_id = admin_user.company_id
        
        user_role = Role.objects.filter(name__iexact='User', tenant=tenant_id, company=company_id ).first()

        if not user_role:
            return JsonResponse({
                'status': False,
                'message': 'User role not found',
                'type': 'error'
            }, status=400)
        try:
            data = parse_request_data(request)
            print(data)

            tenant = Tenant.objects.filter(id=tenant_id).first()
            if not tenant:
                tenant = Tenant.objects.create(name="Default Tenant", subdomain="default")

            # Validate required fields
            if not data.get('first_name', '').strip():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'First Name is required', 'toast': 'true', 'type': 'error'
                }, status=400)

            if not data.get('email', '').strip():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Email is required', 'toast': 'true', 'type': 'error'
                }, status=400)

            if User.objects.filter(email=data['email'].strip(),tenant_id=tenant_id).exists():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'A user with this email already exists',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            # Defaults for system-required fields
            if not data.get('username'):
                data['username'] = ''
            if not data.get('last_name'):
                data['last_name'] = ''
            if not data.get('status'):
                data['status'] = 'Active'
            if not data.get('password_hash'):
                data['password_hash'] = 'changeme'  # placeholder until auth is implemented
            password = data.get('password')
            if not password:
                return JsonResponse({
                    'status': False,
                    'message': 'Password is required',
                    'type': 'error'
                }, status=400)
            hashed_password = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")
            tenant_id = data.get("tenant_id")
            department_id = data.get("department_id")
            status_id = data.get("status_id")


            username=(data.get('username') or '').strip()

            if not username:
                 username = f"{data.get('first_name', '').strip()}.{data.get('last_name', '').strip()}".strip('.').lower()

            base_username = username
            counter=1
            max_attempts =100
            was_modified=False

            while User.objects.filter(username=username).exists():
                if counter >max_attempts:
                    raise Exception("unable to generate unique username")
                
                username=f"{base_username}{counter}"
                counter+=1
                was_modified =True
            
            
            user = User.objects.create(
                username=username,
                tenant_id=tenant_id,
                company_id=company_id,
                role=user_role,
                department_id=department_id,
                password_hash=hashed_password,
                first_name=data['first_name'].strip(),
                last_name=(data.get('last_name')or '').strip() or None,
                email=data['email'].strip(),
                phone_number=data.get('phone_number') or None,
                status_id=status_id,
                designation=data.get('designation') or None,
                employee_id=data.get('employee_id') or None,
                is_active=int(status_id) == 1
            )
            # user.set_password(password)
            # user.save()
            serializer = UserSerializer(user)
            message="User created Succefully and Password reset link sent to email"
            if was_modified:
               message = "Username already existed, so it was auto-adjusted and  Password reset link sent to email"
            reset_token =str(uuid.uuid4())
            PasswordResetToken.objects.create(
            user_id=user.user_id ,
            token=reset_token,
            expires_at=timezone.now() + timedelta(minutes=PasswordService.RESET_TOKEN_EXPIRY_MINUTES),
            is_used=False,
              email = user.email,
              user_type = 'user'


            )
            reset_pass_link = f"{os.getenv('RESET_PASS_URL').rstrip('/')}/set-password?token={reset_token}&email={user.email}&userType=User"
            loginPage_link =f"{os.getenv('RESET_PASS_URL').rstrip('/')}/login"
            if user.email:
                try:
                    subject = "Password Reset Request"
                    message1 = f"Hi {user.email},\nLogin with the below credentials\nemail: {user.email}\n password: {password}\nLogin Url: {loginPage_link}OR\nClick the link below to reset your password:\nReset link:{reset_pass_link}\nIf you didn't request this, please ignore this email.\nThe reset link will expire after 15min and can be used only one time\n"
                    send_mail(
                        subject=subject,
                        message=message1,
                        from_email='oms@spaising.com',
                        recipient_list=[user.email],
                        fail_silently=False
                    )
                except Exception as e:
                    print("Error sending password reset email : ",e)
           
            return JsonResponse({
                    'result': serializer.data,
                    'status': True,
                    'message': message,
                    'toast': 'true', 'type': 'success'
                }, status=201)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class UserMasterDetailAPI(APIView):
    """
    GET    api/user-master/<pk>/  → retrieve
    PUT    api/user-master/<pk>/  → update
    DELETE api/user-master/<pk>/  → soft delete
    """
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
        
    def get_object(self, pk, tenant_id=None):
        try:
            return User.objects.get(pk=pk, tenant_id=tenant_id, deleted_at__isnull=True)
        except User.DoesNotExist:
            return None

    def get(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        tenant_id = admin_user.tenant_id
        user = self.get_object(pk, tenant_id)
        if not user:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'User not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        return JsonResponse({
            'result': UserSerializer(user).data,
            'status': True, 'message': 'User retrieved', 'toast': 'false', 'type': 'success'
        }, status=200)

    def put(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error
        tenant_id = admin_user.tenant_id
        company_id = admin_user.company_id
        role_id = admin_user.role_id
        department_id = admin_user.department_id
        user = self.get_object(pk, tenant_id)
        if not user:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'User not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        try:
            data = parse_request_data(request)

            # Check email uniqueness on update
            new_email = data.get('email', '').strip()
            if new_email and User.objects.filter(email=new_email, tenant_id=tenant_id).exclude(pk=pk).exists():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Email already in use by another user',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            if 'first_name' in data:
                user.first_name = data['first_name'].strip()
            if 'last_name' in data:
                user.last_name = data['last_name'].strip()
            if 'username' in data and data['username']:
                user.username = data['username'].strip()
            if 'email' in data and new_email:
                user.email = new_email
            if 'phone_number' in data:
                user.phone_number = ((data['phone_number']) or '').strip() or None
            if 'status_id' in data:
                user.status_id = data['status_id']
                user.is_active = int(data['status_id']) == 1
            if 'department_id' in data:
                # user.department_id = data['department_id']
                user.department_id = data.get('department_id')
            if 'tenant_id' in data:
                user.tenant_id = data.get('tenant_id')
            if 'designation' in data:
                user.designation = ((data['designation'])or '').strip() or None
            if 'employee_id' in data:
                user.employee_id = ((data['employee_id'])or '').strip() or None
                
            if 'password' in data:
                password = data.get('password')
                if password and password.strip():
                    user.password = data['password'].strip()

            user.save()

            return JsonResponse({
                'result': UserSerializer(user).data,
                'status': True, 'message': 'User updated successfully',
                'toast': 'true', 'type': 'success'
            }, status=200)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        admin_user, error = self.get_admin_user(request)
        if error:
            return error

        tenant_id = admin_user.tenant_id
        user = self.get_object(pk, tenant_id)

        if not user:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'User not found', 'toast': 'true', 'type': 'error'
            }, status=404)

        from django.utils import timezone as tz
        user.deleted_at = tz.now()
        # user.status_id = '1'
        user.save(update_fields=['deleted_at'])

        return JsonResponse({
            'result': None, 'status': True,
            'message': 'User deleted successfully',
            'toast': 'true', 'type': 'success'
        }, status=200)


# ================= UTILITY APIs =================

@method_decorator(csrf_exempt, name='dispatch')
class GenerateAssetTagAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Preview next asset tag without incrementing"""
        try:
            category_id = request.GET.get('category')
            category_code = 'GEN'

            if category_id:
                try:
                    category = AssetCategory.objects.get(pk=category_id)
                    category_code = category.code.upper()[:5]
                except AssetCategory.DoesNotExist:
                    pass

            seq_name = f"asset_tag_{category_code}"
            try:
                seq = NumberSequence.objects.get(name=seq_name)
                next_num = seq.current_number + 1
            except NumberSequence.DoesNotExist:
                next_num = 1

            asset_tag = f"AST-{category_code}-{next_num:05d}"

            return JsonResponse({
                'result': {'asset_tag': asset_tag},
                'status': True,
                'message': 'Asset tag generated',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class GenerateQRCodeAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        """Generate/regenerate QR code for an asset"""
        try:
            asset = Asset.objects.get(pk=pk, deleted_at__isnull=True)
            qr_path = AssetListCreateAPI()._generate_qr_code(asset)

            if qr_path:
                asset.qr_code = qr_path
                asset.save(update_fields=['qr_code'])

            return JsonResponse({
                'result': {'qr_code': qr_path, 'asset_tag': asset.asset_tag},
                'status': True,
                'message': 'QR code generated successfully',
                'toast': 'true',
                'type': 'success'
            })
        except Asset.DoesNotExist:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Asset not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class FetchQRCodeAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """Fetch QR code image for an asset"""
        try:
            asset = Asset.objects.get(pk=pk, deleted_at__isnull=True)

            return JsonResponse({
                'result': {
                    'qr_code': asset.qr_code,
                    'asset_tag': asset.asset_tag,
                    'name': asset.name,
                    'serial_number': asset.serial_number
                },
                'status': True,
                'message': 'QR code fetched',
                'toast': 'false',
                'type': 'success'
            })
        except Asset.DoesNotExist:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Asset not found', 'toast': 'true', 'type': 'error'
            }, status=404)


@method_decorator(csrf_exempt, name='dispatch')
class AssetDocumentUploadAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        """Upload document for an asset"""
        try:
            asset = Asset.objects.get(pk=pk, deleted_at__isnull=True)
            files = request.FILES.getlist('files')

            if not files:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No files provided', 'toast': 'true', 'type': 'error'
                }, status=400)

            allowed_types = ['application/pdf', 'image/jpeg', 'image/png']
            max_size = 10 * 1024 * 1024  # 10MB

            uploaded_docs = []

            for f in files:
                # Validate file type
                if f.content_type not in allowed_types:
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': f'File type {f.content_type} not allowed. Allowed: PDF, JPG, PNG',
                        'toast': 'true', 'type': 'error'
                    }, status=400)

                # Validate file size
                if f.size > max_size:
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': f'File {f.name} exceeds 10MB limit',
                        'toast': 'true', 'type': 'error'
                    }, status=400)

                # Save file
                doc_dir = os.path.join(settings.BASE_DIR, 'staticfiles', 'documents', str(asset.id))
                os.makedirs(doc_dir, exist_ok=True)

                filename = f"{uuid.uuid4().hex}_{f.name}"
                filepath = os.path.join(doc_dir, filename)

                with open(filepath, 'wb+') as dest:
                    for chunk in f.chunks():
                        dest.write(chunk)

                doc = AssetDocument.objects.create(
                    tenant_id=asset.tenant_id,
                    asset=asset,
                    document_type=request.POST.get('document_type', 'General'),
                    document_name=f.name,
                    file_url=f"/static/documents/{asset.id}/{filename}",
                    file_size=f.size,
                    mime_type=f.content_type,
                    description=request.POST.get('description', '')
                )
                uploaded_docs.append(AssetDocumentSerializer(doc).data)

            return JsonResponse({
                'result': uploaded_docs,
                'status': True,
                'message': f'{len(uploaded_docs)} document(s) uploaded successfully',
                'toast': 'true',
                'type': 'success'
            }, status=201)

        except Asset.DoesNotExist:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Asset not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetDocumentDeleteAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def delete(self, request, pk, doc_id):
        """Delete a document"""
        try:
            doc = AssetDocument.objects.get(pk=doc_id, asset_id=pk)
            doc.delete()

            return JsonResponse({
                'result': None,
                'status': True,
                'message': 'Document deleted successfully',
                'toast': 'true',
                'type': 'success'
            })
        except AssetDocument.DoesNotExist:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Document not found', 'toast': 'true', 'type': 'error'
            }, status=404)


# ================= DEPRECIATION APIs =================

@method_decorator(csrf_exempt, name='dispatch')
class CalculateDepreciationAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        """Calculate and store depreciation for an asset"""
        try:
            asset = Asset.objects.get(pk=pk, deleted_at__isnull=True)

            if not asset.purchase_price or not asset.purchase_date:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Purchase price and date are required for depreciation calculation',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            purchase_price = float(asset.purchase_price)
            salvage_value = float(asset.salvage_value or 0)
            useful_life = int(asset.useful_life or 1)
            rate = float(asset.depreciation_rate or 0)
            method = asset.depreciation_method or 'Straight Line'

            # Clear existing records
            DepreciationRecord.objects.filter(asset=asset).delete()

            today = date.today()
            current_date = asset.purchase_date
            book_value = purchase_price
            accumulated = 0
            records = []

            while current_date < today and book_value > salvage_value:
                period_start = current_date
                period_end = current_date + relativedelta(months=1) - timedelta(days=1)

                if method == 'Straight Line':
                    annual_dep = (purchase_price - salvage_value) / useful_life
                    monthly_dep = annual_dep / 12
                else:  # Declining Balance
                    monthly_dep = book_value * (rate / 100) / 12

                if book_value - monthly_dep < salvage_value:
                    monthly_dep = max(book_value - salvage_value, 0)

                accumulated += monthly_dep
                book_value -= monthly_dep

                record = DepreciationRecord(
                    tenant_id=asset.tenant_id,
                    asset=asset,
                    period_start=period_start,
                    period_end=period_end,
                    depreciation_amount=round(monthly_dep, 2),
                    accumulated_depreciation=round(accumulated, 2),
                    book_value=round(book_value, 2),
                    method=method,
                    rate=rate
                )
                records.append(record)

                current_date = current_date + relativedelta(months=1)

            DepreciationRecord.objects.bulk_create(records)

            # Update asset
            asset.accumulated_depreciation = round(accumulated, 2)
            asset.current_value = round(book_value, 2)
            asset.save(update_fields=['accumulated_depreciation', 'current_value'])

            serializer = DepreciationRecordSerializer(records, many=True)

            return JsonResponse({
                'result': {
                    'current_value': round(book_value, 2),
                    'accumulated_depreciation': round(accumulated, 2),
                    'records': serializer.data
                },
                'status': True,
                'message': 'Depreciation calculated successfully',
                'toast': 'true',
                'type': 'success'
            })

        except Asset.DoesNotExist:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Asset not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class DepreciationHistoryAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        """Get depreciation history for an asset"""
        try:
            records = DepreciationRecord.objects.filter(
                asset_id=pk, deleted_at__isnull=True
            ).order_by('period_start')

            serializer = DepreciationRecordSerializer(records, many=True)

            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Depreciation history fetched',
                'toast': 'false',
                'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


# ================= PURCHASE ORDER VALIDATION =================

@method_decorator(csrf_exempt, name='dispatch')
class ValidatePurchaseOrderAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Validate if a Purchase Order number exists in the system"""
        try:
            po_number = request.GET.get('po_number', '').strip()
            if not po_number:
                return JsonResponse({
                    'result': {'valid': False},
                    'status': True,
                    'message': 'PO number is required',
                    'toast': 'false',
                    'type': 'info'
                })

            # Check in FabPoList if available
            po_exists = False
            if FabPoList is not None:
                po_exists = FabPoList.objects.filter(po_no__iexact=po_number).exists()

            if po_exists:
                return JsonResponse({
                    'result': {'valid': True, 'po_number': po_number},
                    'status': True,
                    'message': 'Purchase Order found',
                    'toast': 'false',
                    'type': 'success'
                })
            else:
                return JsonResponse({
                    'result': {'valid': False, 'po_number': po_number},
                    'status': True,
                    'message': 'Purchase Order not found in the system',
                    'toast': 'false',
                    'type': 'error'
                })

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


# ================= BULK UPLOAD API =================

@method_decorator(csrf_exempt, name='dispatch')
class AssetBulkUploadAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Download sample Excel template"""
        if openpyxl is None:
            return JsonResponse({'status': False, 'message': 'openpyxl required'}, status=400)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Assets Upload Template"

        headers = [
            "Asset Name", "Serial Number", "Model Number", "Purchase Date", "Purchase Price",
            "Invoice Number", "Purchase Order Number", "Location", "Department", "Assigned User",
            "Warranty Start Date", "Warranty End Date", "AMC Contract", "Depreciation Method",
            "Depreciation Rate (%)", "Useful Life (Years)", "Salvage Value", "Installation Status",
            "Installed By", "Condition", "Notes"
        ]
        ws.append(headers)

        # Sample data
        ws.append([
            "Sample Laptop", "SN-LAP-12345", "MODEL-DEL-LAT-001", "2024-01-01", "125000",
            "INV/2024/001", "PO/2024/101", "Main Office", "IT Dept", "admin@example.com",
            "2024-01-01", "2025-01-01", "AMC/2024/11", "Straight Line", "10", "3", "5000",
            "Installed", "IT Team", "Working", "Sample note"
        ])

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=asset_bulk_upload_sample.xlsx'
        return response

    def post(self, request):
        """Bulk upload assets from Excel/CSV with strict validation"""
        try:
            file = request.FILES.get('file')
            if not file:
                return JsonResponse({'status': False, 'message': 'No file provided'}, status=400)

            filename = file.name.lower()
            rows_data = []

            # 1. Parse File
            if filename.endswith(('.xlsx', '.xls')):
                if openpyxl is None:
                    return JsonResponse({'status': False, 'message': 'openpyxl required'}, status=400)
                wb = openpyxl.load_workbook(file, data_only=True)
                ws = wb.active
                headers = [str(cell.value).strip() if cell.value else "" for cell in ws[1]]
                for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                    row_dict = {headers[j]: val for j, val in enumerate(row) if j < len(headers)}
                    if any(row_dict.values()):
                        row_dict['_row_num'] = i
                        rows_data.append(row_dict)
            elif filename.endswith('.csv'):
                decoded = file.read().decode('utf-8-sig')
                reader = csv.DictReader(io.StringIO(decoded))
                for i, row in enumerate(reader, start=2):
                    row_dict = {k.strip() if k else "": v.strip() if v else "" for k, v in row.items()}
                    if any(row_dict.values()):
                        row_dict['_row_num'] = i
                        rows_data.append(row_dict)
            else:
                return JsonResponse({'status': False, 'message': 'Use CSV or .xlsx'}, status=400)

            if not rows_data:
                return JsonResponse({'status': False, 'message': 'No data found'}, status=400)

            # 2. System context
            tenant = Tenant.objects.first()
            if not tenant: tenant = Tenant.objects.create(name="Default Tenant", subdomain="default")
            company_obj = Company.objects.filter(tenant=tenant).first()

            success_count = 0
            error_details = []
            creator = AssetListCreateAPI()

            # Date helper
            def parse_dt(val):
                if not val or val in ('None', 'NaT', '-'): return None
                if hasattr(val, 'date'): return val.date()
                if isinstance(val, date): return val
                from datetime import datetime
                val_str = str(val).strip().split(' ')[0]
                for fmt in ('%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d'):
                    try: return datetime.strptime(val_str, fmt).date()
                    except: continue
                return None

            # 3. Process Rows
            for row in rows_data:
                idx = row.get('_row_num')
                errors = []

                # Ultra-lenient Normalized column lookup
                def normalize(s): return str(s).strip().lower().replace(' ', '').replace('_', '').replace('-', '')
                
                norm_row = {normalize(k): v for k, v in row.items() if k and k != '_row_num'}

                def gv(possible_headers):
                    for h in possible_headers:
                        norm_h = normalize(h)
                        if norm_h in norm_row:
                            val = norm_row[norm_h]
                            if val is not None and str(val).strip() not in ('', 'None', 'NaN', 'NaT'): 
                                return str(val).strip()
                    return None

                name = gv(['Asset Name', 'name', 'assetname', 'asset'])
                s_num = gv(['Serial Number', 'serialnumber', 'seiral', 'sn', 'serialno'])
                m_num = gv(['Model Number', 'modelnumber', 'model', 'modelno', 'model_number'])
                loc_name = gv(['Location', 'loc', 'location_name', 'site'])
                dept_name = gv(['Department', 'dept', 'department_name'])
                user_val = gv(['Assigned User', 'assigneduser', 'user', 'owner', 'assigned_to'])
                w_start_raw = gv(['Warranty Start Date', 'warranty_start', 'warrantystart', 'w_start'])
                w_end_raw = gv(['Warranty End Date', 'warranty_end', 'warrantyend', 'w_end'])
                
                w_start = parse_dt(w_start_raw) if w_start_raw else None
                w_end = parse_dt(w_end_raw) if w_end_raw else None

                # Mandatory Validations
                if not m_num: errors.append("Model Number is required")
                if not loc_name: errors.append("Location is required")
                if not user_val: errors.append("Assigned User is required")
                if not w_start: errors.append("Warranty Start Date is required or invalid")
                if not w_end: errors.append("Warranty End Date is required or invalid")

                # System Lookups (Find or Auto-Create)
                # 1. Model
                model_obj = None
                if m_num:
                    model_obj = AssetModel.objects.filter(model_number__iexact=m_num, tenant=tenant).first()
                    if not model_obj:
                        category_obj = get_or_create_category("General", tenant)
                        model_obj = AssetModel.objects.create(
                            model_name=m_num, model_number=m_num,
                            tenant=tenant, category=category_obj,
                            manufacturer="Unknown", default_warranty_months=12
                        )

                # 2. Location
                location_obj = None
                if loc_name:
                    location_obj = Location.objects.filter(name__iexact=loc_name, tenant=tenant).first()
                    if not location_obj:
                        location_obj = get_or_create_location(loc_name, tenant, company_obj)

                # 3. Department
                department_obj = None
                if dept_name:
                    department_obj = Department.objects.filter(name__iexact=dept_name, tenant=tenant).first()
                    if not department_obj:
                        department_obj = get_or_create_department(dept_name, tenant, company_obj)

                # 4. User
                user_obj = None
                if user_val:
                    if "@" in user_val:
                        user_obj = User.objects.filter(email__iexact=user_val, tenant=tenant).first()
                    else:
                        from django.db.models.functions import Concat
                        from django.db.models import Value, CharField
                        user_obj = User.objects.annotate(
                            full_name=Concat('first_name', Value(' '), 'last_name', output_field=CharField())
                        ).filter(full_name__iexact=user_val, tenant=tenant).first()
                        
                        if not user_obj:
                            parts = user_val.split(' ')
                            user_obj = User.objects.filter(first_name__iexact=parts[0], tenant=tenant).first()

                if not user_obj and user_val: 
                    errors.append(f"Assigned User '{user_val}' not found in system")
                
                if errors:
                    error_details.append({'row': idx, 'error': ', '.join(errors)})
                    continue

                # Prepare Payload
                data = {
                    'name': name or model_obj.asset_name or model_obj.model_name or "Unnamed Asset",
                    'serial_number': s_num or "SN" + str(idx),
                    'model': model_obj.id,
                    'location': location_obj.id,
                    'assigned_user': user_obj.id,
                    'department': department_obj.id if department_obj else None,
                    'purchase_date': parse_dt(gv(['Purchase Date', 'purchase_date', 'p_date'])),
                    'purchase_price': float(gv(['Purchase Price', 'purchase_price', 'price']) or 0),
                    'invoice_number': gv(['Invoice Number', 'invoice_number', 'inv_no']),
                    'purchase_order_number': gv(['Purchase Order Number', 'purchase_order_number', 'po_no']),
                    'warranty_start': w_start,
                    'warranty_end': w_end,
                    'amc_contract': gv(['AMC Contract', 'amc_contract']),
                    'depreciation_method': gv(['Depreciation Method', 'depreciation_method', 'method']) or 'Straight Line',
                    'depreciation_rate': float(gv(['Depreciation Rate (%)', 'depreciation_rate', 'rate']) or 0),
                    'useful_life': int(float(gv(['Useful Life (Years)', 'useful_life', 'life']) or 5)),
                    'salvage_value': float(gv(['Salvage Value', 'salvage_value']) or 0),
                    'condition': gv(['Condition', 'condition']) or 'Working',
                    'installation_status': gv(['Installation Status', 'installation_status']),
                    'installed_by': gv(['Installed By', 'installed_by']),
                    'notes': gv(['Notes', 'item_notes']),
                    'status': 'Active'
                }

                serializer = AssetSerializer(data=data)
                if not serializer.is_valid():
                    ser_errors = "; ".join([f"{k}: {', '.join(v)}" for k, v in serializer.errors.items()])
                    error_details.append({'row': idx, 'error': ser_errors})
                    continue

                try:
                    asset_tag = creator._generate_asset_tag(model_obj.category_id)
                    asset = serializer.save(tenant=tenant, asset_tag=asset_tag, created_at=timezone.now(), updated_at=timezone.now())
                    qr_path = creator._generate_qr_code(asset)
                    if qr_path: asset.qr_code = qr_path; asset.save(update_fields=['qr_code'])
                    creator._calculate_depreciation(asset)
                    success_count += 1
                except Exception as save_err:
                    error_details.append({'row': idx, 'error': f"Database error: {str(save_err)}"})

            return JsonResponse({
                'result': {
                    'total_rows': len(rows_data),
                    'success_count': success_count,
                    'error_count': len(error_details),
                    'errors': error_details
                },
                'status': True,
                'message': f'{success_count} assets uploaded, {len(error_details)} errors.',
                'toast': 'true',
                'type': 'success' if success_count > 0 else 'error'
            })

        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# ================= DYNAMIC REPORT API =================

@method_decorator(csrf_exempt, name='dispatch')
class AssetReportAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    AVAILABLE_FIELDS = [
        {'key': 'asset_tag', 'label': 'Asset Tag'},
        {'key': 'name', 'label': 'Asset Name'},
        {'key': 'serial_number', 'label': 'Serial Number'},
        {'key': 'category_name', 'label': 'Category'},
        {'key': 'model_name_display', 'label': 'Model'},
        {'key': 'vendor_name', 'label': 'Vendor'},
        {'key': 'purchase_date', 'label': 'Purchase Date'},
        {'key': 'purchase_price', 'label': 'Purchase Price'},
        {'key': 'invoice_number', 'label': 'Invoice Number'},
        {'key': 'purchase_order_number', 'label': 'PO Number'},
        {'key': 'warranty_start', 'label': 'Warranty Start'},
        {'key': 'warranty_end', 'label': 'Warranty End'},
        {'key': 'is_under_warranty', 'label': 'Under Warranty'},
        {'key': 'amc_contract', 'label': 'AMC Contract'},
        {'key': 'depreciation_method', 'label': 'Depreciation Method'},
        {'key': 'depreciation_rate', 'label': 'Depreciation Rate'},
        {'key': 'useful_life', 'label': 'Useful Life'},
        {'key': 'salvage_value', 'label': 'Salvage Value'},
        {'key': 'current_value', 'label': 'Current Value'},
        {'key': 'accumulated_depreciation', 'label': 'Accumulated Depreciation'},
        {'key': 'status', 'label': 'Status'},
        {'key': 'condition', 'label': 'Condition'},
        {'key': 'location_name', 'label': 'Location'},
        {'key': 'department_name', 'label': 'Department'},
        {'key': 'assigned_user_name', 'label': 'Assigned To'},
        {'key': 'installation_status', 'label': 'Installation Status'},
        {'key': 'installed_by', 'label': 'Installed By'},
        {'key': 'notes', 'label': 'Notes'},
        {'key': 'created_at', 'label': 'Created At'},
    ]

    def get(self, request):
        """Get asset report data with dynamic fields"""
        try:
            # Get selected fields from query params
            fields_param = request.GET.get('fields', '')
            selected_fields = [f.strip() for f in fields_param.split(',') if f.strip()] if fields_param else None

            # If no fields specified, return available fields list
            if not selected_fields:
                return JsonResponse({
                    'result': {'available_fields': self.AVAILABLE_FIELDS},
                    'status': True,
                    'message': 'Available report fields',
                    'toast': 'false',
                    'type': 'success'
                })

            # Fetch all assets
            assets = Asset.objects.filter(
                deleted_at__isnull=True
            ).select_related(
                'category', 'model', 'vendor', 'location',
                'department', 'assigned_user'
            ).order_by('-id')

            # Filters
            search = request.GET.get('search', '').strip()
            if search:
                assets = assets.filter(
                    Q(asset_tag__icontains=search) |
                    Q(serial_number__icontains=search) |
                    Q(name__icontains=search)
                )

            if request.GET.get('category'):
                assets = assets.filter(category_id=request.GET.get('category'))
            if request.GET.get('condition'):
                assets = assets.filter(condition=request.GET.get('condition'))
            if request.GET.get('location'):
                assets = assets.filter(location_id=request.GET.get('location'))
            if request.GET.get('department'):
                assets = assets.filter(department_id=request.GET.get('department'))

            serializer = AssetSerializer(assets, many=True)
            all_data = serializer.data

            # Filter to only selected fields
            valid_keys = [f['key'] for f in self.AVAILABLE_FIELDS]
            selected_valid = [f for f in selected_fields if f in valid_keys]

            report_data = []
            for item in all_data:
                row = {}
                for field in selected_valid:
                    row[field] = item.get(field, '-')
                report_data.append(row)

            # Build column headers
            field_map = {f['key']: f['label'] for f in self.AVAILABLE_FIELDS}
            columns = [{'key': f, 'label': field_map.get(f, f)} for f in selected_valid]

            return JsonResponse({
                'result': {
                    'columns': columns,
                    'data': report_data,
                    'total_records': len(report_data),
                    'available_fields': self.AVAILABLE_FIELDS
                },
                'status': True,
                'message': 'Report generated successfully',
                'toast': 'false',
                'type': 'success'
            })

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)
