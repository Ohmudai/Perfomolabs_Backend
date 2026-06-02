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
from rest_framework.permissions import AllowAny, IsAuthenticated
from core.services.password_service import PasswordService
from apps.client_user.models.Common import company
from apps.client_user.paginators.common.pagination import MasterPagination
from core.models import ( Department, Company, Tenant , Role)
from core.models.user.users import User
# from django.core.mail import send_mail
from core.tasks import send_email_task
from core.models.auth.password_reset_token import PasswordResetToken

from django.conf import settings
from apps.maintanance.models import (
    Asset, AssetCategory, AssetModel, Vendor, Location,
    AssetDocument, NumberSequence, DepreciationRecord, AssetMovement,
    AssetRequisition, AssetRequisitionItem, ActivityLog,
    PurchaseOrder, PurchaseOrderItem,
    GoodsReceiptNote, GRNItem,
    QCInspection, QCItem,
    InventoryStock, GoodsIssue,
    PurchaseRequisition,
)
# from apps.maintanance.serializers.asset_serializer import (
#     AssetSerializer, AssetListSerializer, AssetCategorySerializer,
#     AssetModelSerializer, VendorSerializer, LocationSerializer,
#     DepartmentSerializer, UserSerializer, AssetDocumentSerializer,
#     DepreciationRecordSerializer
# )
from core.serializers.user_auth_serializer import( DepartmentSerializer, UserSerializer )
from core.mixins.user_mixin import UserMixin

_mixin = UserMixin()

from apps.maintanance.serializers.asset_serializer import (
    AssetSerializer, AssetListSerializer, AssetCategorySerializer,
    AssetModelSerializer, VendorSerializer, LocationSerializer,
    AssetDocumentSerializer,
    DepreciationRecordSerializer,
    AssetRequisitionSerializer, AssetRequisitionItemSerializer,
    PurchaseOrderSerializer, PurchaseOrderListSerializer,
    PurchaseOrderItemSerializer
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
        category_type="General"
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


def get_or_create_model(value, tenant, category):
    """
    Resolve an AssetModel from either:
      - a numeric ID (integer or digit-only string) → look up by PK
      - a model name string → find-or-create by model_name
    """
    if not value:
        return None
    # If value is already a numeric PK, look it up directly
    try:
        pk = int(value)
        obj = AssetModel.objects.filter(pk=pk, tenant=tenant, deleted_at__isnull=True).first()
        if obj:
            return obj
    except (ValueError, TypeError):
        pass
    # Otherwise treat as a name (text-based create flow)
    name_str = str(value).strip()
    if not name_str:
        return None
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        tenant_id = user.tenant_id
        try:
            assets = Asset.objects.filter(
                tenant_id=tenant_id,
                deleted_at__isnull=True
            ).select_related(
                'category', 'model', 'model__oem_vendor', 'vendor', 'location',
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

            if request.GET.get('location_id'):
                assets = assets.filter(location_id=request.GET.get('location_id'))

            if request.GET.get('department'):
                assets = assets.filter(department_id=request.GET.get('department'))

            if request.GET.get('condition'):
                assets = assets.filter(condition=request.GET.get('condition'))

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            data = parse_request_data(request)

            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Tenant not found', 'toast': 'true', 'type': 'error'
                }, status=400)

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

            # Resolve all FK fields; model supports both numeric PK and name string
            category_obj = get_or_create_category(data.get('category'), tenant)
            location_obj = get_or_create_location(data.get('location'), tenant, company)
            department_obj = get_or_create_department(data.get('department'), tenant, company)
            model_obj = get_or_create_model(data.get('model'), tenant, category_obj)

            # Vendor is auto-derived from model.oem_vendor inside Asset.save() — skip manual resolution
            data['category'] = model_obj.category_id if model_obj else (category_obj.id if category_obj else None)
            data['vendor'] = None  # set automatically by Asset.save() via model.oem_vendor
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

    def get_object(self, pk, tenant_id):
        try:
            return Asset.objects.select_related(
                'category', 'model', 'model__oem_vendor', 'vendor', 'location',
                'department', 'assigned_user'
            ).prefetch_related(
                'assetdocument_set', 'assetmovement_set', 'depreciation_records'
            ).get(pk=pk, tenant_id=tenant_id, deleted_at__isnull=True)
        except Asset.DoesNotExist:
            return None

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        asset = self.get_object(pk, user.tenant_id)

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        asset = self.get_object(pk, user.tenant_id)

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


            tenant = Tenant.objects.filter(id=user.tenant_id).first()

            if not tenant:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Tenant not found', 'toast': 'true', 'type': 'error'
                }, status=400)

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

            # Resolve all FK fields; model supports both numeric PK and name string
            category_obj = get_or_create_category(data.get('category'), tenant)
            location_obj = get_or_create_location(data.get('location'), tenant, company)
            department_obj = get_or_create_department(data.get('department'), tenant, company)
            model_obj = get_or_create_model(data.get('model'), tenant, category_obj)

            # Vendor is auto-derived from model.oem_vendor inside Asset.save() — skip manual resolution
            data['category'] = model_obj.category_id if model_obj else (category_obj.id if category_obj else None)
            data['vendor'] = None  # set automatically by Asset.save() via model.oem_vendor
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        asset = self.get_object(pk, user.tenant_id)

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


# SUPPORTING APIs

@method_decorator(csrf_exempt, name='dispatch')
class AssetCategoryListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            categories = AssetCategory.objects.filter(
                tenant_id=user.tenant_id,
                is_active=True, deleted_at__isnull=True
            ).order_by('name')

            parent_param = request.GET.get('parent')
            root_param = request.GET.get('root')
            if root_param:
                categories = categories.filter(parent__isnull=True)
            elif parent_param:
                categories = categories.filter(parent_id=parent_param)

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            models = AssetModel.objects.filter(
                tenant_id=user.tenant_id,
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            vendors = Vendor.objects.filter(
                tenant_id=user.tenant_id,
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            locations = Location.objects.filter(
                tenant_id=user.tenant_id,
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            departments = Department.objects.filter(
                tenant_id=user.tenant_id,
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
            user, error_response = _mixin.get_user(request)
            if error_response:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Authentication required', 'toast': 'true', 'type': 'error'
                }, status=401)

            users = User.objects.filter(
                deleted_at__isnull=True,
                company_id=user.company_id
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
        
# USER MASTER CRUD 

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
                    subject = "MES Portal Login Information"
                    message1 = f"Hi {user.email},\nLogin with the below credentials\nemail: {user.email}\n password: {password}\nLogin Url: {loginPage_link}OR\nClick the link below to reset your password:\nReset link:{reset_pass_link}\nIf you didn't request this, please ignore this email.\nThe reset link will expire after 15min and can be used only one time\n"
                    send_email_task.delay(
                        subject,
                        message1,
                        [user.email]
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

# UTILITY APIs 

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            asset = Asset.objects.get(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True)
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            asset = Asset.objects.get(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True)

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            asset = Asset.objects.get(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True)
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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            doc = AssetDocument.objects.get(pk=doc_id, asset_id=pk, tenant_id=user.tenant_id)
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


# DEPRECIATION APIs 

@method_decorator(csrf_exempt, name='dispatch')
class CalculateDepreciationAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, pk):
        """Calculate and store depreciation for an asset"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            asset = Asset.objects.get(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True)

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
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
        try:
            if not Asset.objects.filter(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True).exists():
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'Asset not found', 'toast': 'true', 'type': 'error'
                }, status=404)
            records = DepreciationRecord.objects.filter(
                asset_id=pk, tenant_id=user.tenant_id, deleted_at__isnull=True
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


# PURCHASE ORDER VALIDATION 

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


# BULK UPLOAD API 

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
        """Bulk upload assets from Excel/CSV with strict validation."""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            file = request.FILES.get('file')
            if not file:
                return JsonResponse({'status': False, 'message': 'No file was provided for upload.'}, status=400)

            filename = file.name.lower()
            rows_data = []

            # 1. Parse File
            if filename.endswith(('.xlsx', '.xls')):
                if openpyxl is None:
                    return JsonResponse({'status': False, 'message': 'Requirement "openpyxl" is missing on server. Please contact administrator.'}, status=400)
                
                if filename.endswith('.xls'):
                    return JsonResponse({'status': False, 'message': 'Legacy Excel (.xls) is not supported. Please save as .xlsx and try again.'}, status=400)

                try:
                    wb = openpyxl.load_workbook(file, data_only=True)
                    ws = wb.active
                    if not ws or ws.max_row < 2:
                         return JsonResponse({'status': False, 'message': 'The Excel file is empty or has no data rows.'}, status=400)

                    headers = [str(cell.value).strip() if cell.value else "" for cell in ws[1]]
                    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                        row_dict = {headers[j]: val for j, val in enumerate(row) if j < len(headers)}
                        if any(val is not None and str(val).strip() != "" for val in row_dict.values()):
                            row_dict['_row_num'] = i
                            rows_data.append(row_dict)
                except Exception as file_err:
                    return JsonResponse({'status': False, 'message': f'Failed to read Excel file: {str(file_err)}'}, status=400)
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

            # 2. System context — use the authenticated user's tenant
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'status': False, 'message': 'Tenant not found'}, status=400)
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
                    # Priority 1: Employee ID (employee_id is the actual model field)
                    user_obj = User.objects.filter(employee_id__iexact=user_val, tenant=tenant).first()

                    # Priority 2: Username (unique identifier, reliable match)
                    if not user_obj:
                        user_obj = User.objects.filter(username__iexact=user_val, tenant=tenant).first()

                    # Priority 3: Email (only attempt when value contains '@')
                    if not user_obj and "@" in user_val:
                        user_obj = User.objects.filter(email__iexact=user_val, tenant=tenant).first()

                    # Priority 4: Full Name (annotated concat of first + last)
                    if not user_obj:
                        from django.db.models.functions import Concat
                        from django.db.models import Value, CharField
                        user_obj = User.objects.annotate(
                            full_name=Concat('first_name', Value(' '), 'last_name', output_field=CharField())
                        ).filter(full_name__iexact=user_val, tenant=tenant).first()

                        # Fallback: First name only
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
                    'assigned_user': user_obj.user_id,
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
            print("CRITICAL BULK UPLOAD ERROR:", str(e))
            return JsonResponse({'status': False, 'message': f'Server Error during upload: {str(e)}'}, status=400)


# ASSET REQUISITION API 
@method_decorator(csrf_exempt, name='dispatch')
class AssetRequisitionAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            requisitions = AssetRequisition.objects.filter(
                tenant_id=user.tenant_id
            ).order_by('-request_date')
            serializer = AssetRequisitionSerializer(requisitions, many=True)
            return JsonResponse({
                'result': serializer.data, 'status': True, 'message': 'Requisitions fetched'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)

    def post(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'result': None, 'status': False, 'message': 'Tenant not found'}, status=400)
            
            # User and Department lookups
            requested_by = None
            if data.get('requested_by'):
                requested_by = User.objects.filter(pk=data['requested_by']).first()
            
            department = None
            if data.get('department'):
                department = Department.objects.filter(pk=data['department']).first()

            # Resolve requester location
            requester_location = None
            if data.get('requester_location'):
                requester_location = Location.objects.filter(pk=data['requester_location']).first()
            elif requested_by and hasattr(requested_by, 'location'):
                requester_location = requested_by.location

            # Determine status and approval step
            submit_status = data.get('status', 'Draft')
            approval_step = 0
            if submit_status == 'Pending':
                approval_step = 1  # Step 1: Pending MM Approval

            with transaction.atomic():
                requisition = AssetRequisition.objects.create(
                    tenant=tenant,
                    requested_by=requested_by,
                    department=department,
                    requester_location=requester_location,
                    status=submit_status,
                    approval_step=approval_step,
                    priority=data.get('priority', 'Medium'),
                    purpose=data.get('purpose', 'Additional'),
                    justification=data.get('justification'),
                    expected_delivery_date=data.get('expected_delivery_date') or None,
                    special_requirements=data.get('special_requirements'),
                    notes=data.get('notes')
                )

                # Create Item (Form only supports one item for now based on UI description)
                AssetRequisitionItem.objects.create(
                    tenant=tenant,
                    requisition=requisition,
                    asset_category_id=data.get('asset_category'),
                    asset_sub_category_id=data.get('asset_sub_category'),
                    asset_model_id=data.get('model'),
                    quantity_requested=int(data.get('quantity', 1))
                )

            return JsonResponse({
                'result': AssetRequisitionSerializer(requisition).data,
                'status': True,
                'message': f'Requisition {requisition.requisition_no} created successfully',
                'toast': 'true', 'type': 'success'
            }, status=201)

        except Exception as e:
            return JsonResponse({
                'message': str(e), 'status': False, 'toast': 'true', 'type': 'error'
            }, status=400)

# ASSET TRANSFER / MOVEMENT API
@method_decorator(csrf_exempt, name='dispatch')
class AssetTransferAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """List all transfers"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            transfers = AssetMovement.objects.filter(
                tenant_id=user.tenant_id
            ).select_related(
                'asset', 'from_location', 'to_location', 'approved_by'
            ).order_by('-created_at')

            result = []
            for t in transfers:
                result.append({
                    'id': t.id,
                    'asset_id': t.asset_id,
                    'asset_tag': t.asset.asset_tag if t.asset else '-',
                    'asset_name': t.asset.name if t.asset else '-',
                    'transfer_type': t.transfer_type,
                    'transfer_category': t.transfer_category,
                    'from_location': t.from_location_id,
                    'from_location_name': t.from_location.name if t.from_location else '-',
                    'from_unit': t.from_unit,
                    'from_floor': t.from_floor,
                    'from_line': t.from_line,
                    'from_department': t.from_department,
                    'to_location': t.to_location_id,
                    'to_location_name': t.to_location.name if t.to_location else '-',
                    'to_unit': t.to_unit,
                    'to_floor': t.to_floor,
                    'to_line': t.to_line,
                    'to_department': t.to_department,
                    'transfer_date': t.transfer_date,
                    'return_date': t.return_date,
                    'reason': t.reason,
                    'condition_before': t.condition_before,
                    'status': t.status,
                    'approved_by': t.approved_by_id,
                    'created_at': t.created_at,
                })

            return JsonResponse({
                'result': result, 'status': True,
                'message': 'Transfers fetched successfully'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create asset transfer records for multiple selected assets"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            data = parse_request_data(request)

            # Asset selection logic
            asset_ids = data.get('asset_ids', [])
            if not asset_ids:
                return JsonResponse({
                    'result': None, 'status': False,
                    'message': 'No assets selected for transfer',
                    'toast': 'true', 'type': 'error'
                }, status=400)

            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'result': None, 'status': False, 'message': 'Tenant not found'}, status=400)

            # Shared transfer data
            transfer_type = data.get('transfer_type', 'Permanent')
            transfer_category = data.get('transfer_category', '')
            from_location_id = data.get('from_location')
            to_location_id = data.get('to_location')
            transfer_date = data.get('transfer_date') or timezone.now().date()
            return_date = data.get('return_date') or None
            reason = data.get('reason', '')
            condition_before = data.get('condition', 'Good')

            # Source location details
            from_unit = data.get('from_unit', '')
            from_floor = data.get('from_floor', '')
            from_line = data.get('from_line', '')
            from_department = data.get('from_department', '')

            # Destination location details
            to_unit = data.get('to_unit', '')
            to_floor = data.get('to_floor', '')
            to_line = data.get('to_line', '')
            to_department = data.get('to_department', '')

            # Determine status based on transfer category:
            # Internal Transfer → auto-allocate (status = Approved)
            # External Transfer → pending allocation step
            # Unit to Unit     → standard approval flow
            if transfer_category == 'Internal Transfer':
                initial_status = 'Completed'
            else:
                initial_status = 'Pending'

            # Validate: same location check (only when location IDs are provided)
            if from_location_id and to_location_id and str(from_location_id) == str(to_location_id):
                # Allow same location if units differ (unit-to-unit within same location)
                if not (from_unit and to_unit and from_unit != to_unit):
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': 'Transfer not required for same location',
                        'toast': 'true', 'type': 'error'
                    }, status=400)

            success_count = 0
            moved_assets = []

            for asset_id in asset_ids:
                try:
                    asset = Asset.objects.get(pk=asset_id, tenant_id=user.tenant_id, deleted_at__isnull=True)

                    movement = AssetMovement.objects.create(
                        tenant=tenant,
                        asset=asset,
                        transfer_type=transfer_type,
                        transfer_category=transfer_category or None,
                        from_location_id=from_location_id,
                        to_location_id=to_location_id,
                        from_unit=from_unit,
                        from_floor=from_floor,
                        from_line=from_line,
                        from_department=from_department,
                        to_unit=to_unit,
                        to_floor=to_floor,
                        to_line=to_line,
                        to_department=to_department,
                        transfer_date=transfer_date,
                        return_date=return_date,
                        reason=reason,
                        condition_before=condition_before,
                        status=initial_status
                    )

                    # For Internal Transfer: auto-update asset location
                    if transfer_category == 'Internal Transfer' and to_location_id:
                        Asset.objects.filter(pk=asset_id).update(
                            location_id=to_location_id,
                            floor=to_floor,
                            line=to_line,
                            updated_at=timezone.now()
                        )

                    success_count += 1
                    moved_assets.append(asset.asset_tag)
                except Asset.DoesNotExist:
                    continue
                except Exception as e:
                    print(f"Error moving asset {asset_id}: {str(e)}")

            return JsonResponse({
                'result': {'moved_assets': moved_assets, 'count': success_count},
                'status': True,
                'message': f'Successfully requested transfer for {success_count} asset(s)',
                'toast': 'true', 'type': 'success'
            }, status=201)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': f'Server Error: {str(e)}',
                'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetTransferDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            transfer = AssetMovement.objects.select_related(
                'asset', 'from_location', 'to_location', 'approved_by'
            ).get(pk=pk, tenant_id=user.tenant_id)
            data = {
                'id': transfer.id,
                'asset_id': transfer.asset_id,
                'asset_tag': transfer.asset.asset_tag if transfer.asset else None,
                'asset_name': transfer.asset.name if transfer.asset else None,
                'transfer_type': transfer.transfer_type,
                'transfer_category': transfer.transfer_category,
                'from_location': transfer.from_location_id,
                'from_location_name': transfer.from_location.name if transfer.from_location else None,
                'from_unit': transfer.from_unit,
                'from_floor': transfer.from_floor,
                'from_line': transfer.from_line,
                'from_department': transfer.from_department,
                'to_location': transfer.to_location_id,
                'to_location_name': transfer.to_location.name if transfer.to_location else None,
                'to_unit': transfer.to_unit,
                'to_floor': transfer.to_floor,
                'to_line': transfer.to_line,
                'to_department': transfer.to_department,
                'transfer_date': transfer.transfer_date,
                'return_date': transfer.return_date,
                'reason': transfer.reason,
                'condition_before': transfer.condition_before,
                'rejection_comment': transfer.rejection_comment,
                'status': transfer.status,
                'received_at': transfer.received_at,
                'approved_by_name': f"{transfer.approved_by.first_name} {transfer.approved_by.last_name}".strip() if transfer.approved_by else None,
                'created_at': transfer.created_at,
            }
            return JsonResponse({'result': data, 'status': True, 'message': 'Transfer details fetched'})
        except AssetMovement.DoesNotExist:
            return JsonResponse({'result': None, 'status': False, 'message': 'Transfer not found'}, status=404)

    def put(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            transfer = AssetMovement.objects.get(pk=pk, tenant_id=user.tenant_id)
            data = parse_request_data(request)

            # Same-location validation on update
            from_loc = data.get('from_location') or transfer.from_location_id
            to_loc = data.get('to_location') or transfer.to_location_id
            from_unit = data.get('from_unit') or transfer.from_unit
            to_unit = data.get('to_unit') or transfer.to_unit
            if from_loc and to_loc and str(from_loc) == str(to_loc):
                if not (from_unit and to_unit and from_unit != to_unit):
                    return JsonResponse({
                        'result': None, 'status': False,
                        'message': 'Transfer not required for same location',
                        'toast': 'true', 'type': 'error'
                    }, status=400)

            updatable_fields = [
                'transfer_type', 'transfer_category',
                'to_location', 'return_date', 'reason', 'status', 'condition_before',
                'from_unit', 'from_floor', 'from_line', 'from_department',
                'to_unit', 'to_floor', 'to_line', 'to_department',
            ]
            for field in updatable_fields:
                if field in data:
                    val = data[field]
                    if field == 'to_location':
                        transfer.to_location_id = val
                    elif field == 'return_date':
                        transfer.return_date = val or None
                    else:
                        setattr(transfer, field, val)

            transfer.save()

            # Logic to update the actual Asset's location and details when approved/completed
            if transfer.status in ['Approved', 'Completed', 'Received']:
                asset = transfer.asset
                if asset:
                    if transfer.to_location_id:
                        asset.location_id = transfer.to_location_id
                    
                    asset.floor = transfer.to_floor
                    asset.line = transfer.to_line
                    
                    # Update department if it changed
                    if transfer.to_department:
                        from core.models import Department
                        try:
                            dept = Department.objects.filter(name=transfer.to_department).first()
                            if dept:
                                asset.department = dept
                        except:
                            pass
                    
                    asset.save()

            return JsonResponse({
                'status': True, 'message': 'Transfer updated successfully',
                'toast': 'true', 'type': 'success'
            })
        except AssetMovement.DoesNotExist:
            return JsonResponse({'status': False, 'message': 'Transfer not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# REQUISITION DETAIL API
@method_decorator(csrf_exempt, name='dispatch')
class AssetRequisitionDetailAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            req = AssetRequisition.objects.select_related(
                'requested_by', 'department'
            ).prefetch_related('items__asset_category', 'items__asset_model').get(pk=pk, tenant_id=user.tenant_id)
            serializer = AssetRequisitionSerializer(req)
            return JsonResponse({'result': serializer.data, 'status': True, 'message': 'Requisition details fetched'})
        except AssetRequisition.DoesNotExist:
            return JsonResponse({'result': None, 'status': False, 'message': 'Requisition not found'}, status=404)

    def put(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        try:
            req = AssetRequisition.objects.get(pk=pk, tenant_id=user.tenant_id)
            data = json.loads(request.body)

            with transaction.atomic():
                if 'priority' in data:
                    req.priority = data['priority']
                if 'purpose' in data:
                    req.purpose = data['purpose']
                if 'justification' in data:
                    req.justification = data['justification']
                if 'expected_delivery_date' in data:
                    req.expected_delivery_date = data['expected_delivery_date'] or None
                if 'special_requirements' in data:
                    req.special_requirements = data['special_requirements']
                if 'notes' in data:
                    req.notes = data['notes']
                if 'status' in data:
                    req.status = data['status']

                req.save()

                # Update item if provided
                if data.get('asset_category') or data.get('model') or data.get('quantity'):
                    item = req.items.first()
                    if item:
                        if data.get('asset_category'):
                            item.asset_category_id = data['asset_category']
                        if 'asset_sub_category' in data:
                            item.asset_sub_category_id = data['asset_sub_category']
                        if data.get('model'):
                            item.asset_model_id = data['model']
                        if data.get('quantity'):
                            item.quantity_requested = int(data['quantity'])
                        item.save()

            return JsonResponse({
                'status': True, 'message': 'Requisition updated successfully',
                'toast': 'true', 'type': 'success'
            })
        except AssetRequisition.DoesNotExist:
            return JsonResponse({'status': False, 'message': 'Requisition not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# DYNAMIC REPORT API 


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
        {'key': 'assigned_user_full_name', 'label': 'Assigned To (Full Name)'},
        {'key': 'installation_status', 'label': 'Installation Status'},
        {'key': 'installed_by', 'label': 'Installed By'},
        {'key': 'notes', 'label': 'Notes'},
        {'key': 'gr_date', 'label': 'GR Date'},
        {'key': 'created_at', 'label': 'Created At'},
    ]

    def get(self, request):
        """Get asset report data with dynamic fields"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Authentication required', 'toast': 'true', 'type': 'error'
            }, status=401)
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

            # Fetch assets scoped to current tenant
            assets = Asset.objects.filter(
                tenant_id=user.tenant_id,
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

# ASSET ALLOCATION / STOCK CHECK API 

@method_decorator(csrf_exempt, name='dispatch')
class AvailableAssetListAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Fetch available assets filtered by requisition criteria"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            requisition_id = request.GET.get('requisition_id')

            # Start with assets that are "In Stock" and not already allocated
            assets = Asset.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True,
                status__in=['In Stock', 'Available', 'Working', 'Active', 'Unallocated']
            ).select_related('category', 'model', 'location')

            if requisition_id:
                try:
                    req = AssetRequisition.objects.get(pk=requisition_id, tenant_id=user.tenant_id)
                    item = req.items.first()
                    if item:
                        if item.asset_model:
                            assets = assets.filter(model=item.asset_model)
                        elif item.asset_category:
                            assets = assets.filter(category=item.asset_category)
                except AssetRequisition.DoesNotExist:
                    pass

            serializer = AssetListSerializer(assets, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Available assets fetched successfully'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetAllocationAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Allocate assets to a requisition"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'message': 'Authentication required', 'status': False}, status=401)
        from django.db import transaction
        try:
            data = parse_request_data(request)
            requisition_id = data.get('requisition_id')
            asset_ids = data.get('asset_ids', [])

            if not asset_ids:
                return JsonResponse({'message': 'No assets selected', 'status': False}, status=400)

            tenant = Tenant.objects.filter(id=user.tenant_id).first()

            with transaction.atomic():
                # Update assets status — only within current tenant
                assets = Asset.objects.filter(id__in=asset_ids, tenant_id=user.tenant_id)
                assets.update(
                    status='Allocated',
                    updated_at=timezone.now()
                )

                # Update requisition status if applicable — only within current tenant
                if requisition_id:
                    AssetRequisition.objects.filter(pk=requisition_id, tenant_id=user.tenant_id).update(
                        status='Approved',
                        updated_at=timezone.now()
                    )

                # Record in ActivityLog
                ActivityLog.objects.create(
                    tenant=tenant,
                    user="System",
                    action="ALLOCATE",
                    module="Asset",
                    description=f"Allocated assets {list(assets.values_list('asset_tag', flat=True))} to requisition {requisition_id}"
                )

            return JsonResponse({
                'status': True,
                'message': f'Successfully allocated {len(asset_ids)} asset(s)',
                'toast': 'true', 'type': 'success'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class AssetTransferApprovalAPI(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Fetch pending transfer requests"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            transfers = AssetMovement.objects.filter(
                tenant_id=user.tenant_id,
                status__in=['Pending', 'Pending Allocation']
            ).select_related('asset', 'from_location', 'to_location').order_by('-created_at')
            
            result = []
            for t in transfers:
                result.append({
                    'id': t.id,
                    'asset_tag': t.asset.asset_tag if t.asset else '-',
                    'asset_name': t.asset.name if t.asset else '-',
                    'from_location': t.from_location.name if t.from_location else '-',
                    'to_location': t.to_location.name if t.to_location else '-',
                    'transfer_type': t.transfer_type,
                    'transfer_date': t.transfer_date,
                    'reason': t.reason,
                    'status': t.status,
                    'created_at': t.created_at
                })
            
            return JsonResponse({'result': result, 'status': True})
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)

    def post(self, request):
        """Approve or Reject transfers (individual or bulk)"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'message': 'Authentication required', 'status': False}, status=401)
        from django.db import transaction
        try:
            data = parse_request_data(request)
            action = data.get('action')  # 'Approved' or 'Rejected'
            transfer_ids = data.get('transfer_ids', [])
            comment = data.get('comment', '').strip()

            if not transfer_ids:
                return JsonResponse({'message': 'No transfers selected', 'status': False}, status=400)

            if action not in ['Approved', 'Rejected']:
                return JsonResponse({'message': 'Invalid action', 'status': False}, status=400)

            # Rejection requires a comment
            if action == 'Rejected' and not comment:
                return JsonResponse({
                    'message': 'Comment is mandatory when rejecting a transfer',
                    'status': False, 'toast': 'true', 'type': 'error'
                }, status=400)

            with transaction.atomic():
                transfers = AssetMovement.objects.filter(id__in=transfer_ids, tenant_id=user.tenant_id, status__in=['Pending', 'Pending Allocation'])
                
                if action == 'Approved':
                    for t in transfers:
                        t.status = 'Approved'
                        t.save()
                        
                        # Apply the change to the Asset based on transfer_type
                        asset = t.asset
                        if asset:

                            old_location = asset.location.name if asset.location else "None"
                            move_type = t.transfer_type or 'Permanent'

                            if move_type == 'Permanent':
                                # Permanent: Move asset to new location, update details
                                asset.location = t.to_location
                                asset.floor = t.to_floor
                                asset.line = t.to_line
                                if t.to_department:
                                    from core.models import Department
                                    try:
                                        dept = Department.objects.filter(name=t.to_department).first()
                                        if dept:
                                            asset.department = dept
                                    except:
                                        pass
                                
                                asset.status = 'Unallocated'
                                asset.assigned_user = None
                                asset.save()
                                
                                # Once asset is updated, movement is Completed
                                t.status = 'Completed'
                                t.save()
                            else:
                                # Temporary: Asset stays at current location
                                # Location NOT changed — only marked as approved
                                pass
                            
                            # Record in ActivityLog
                            ActivityLog.objects.create(
                                tenant=t.tenant,
                                user="System",
                                action="TRANSFER_APPROVE",
                                module="Asset",
                                record_id=asset.id,
                                description=f"Transfer ({move_type}) approved and completed for {asset.asset_tag}. From {old_location} to {t.to_location.name if t.to_location else 'N/A'}"
                            )
                else:
                    for t in transfers:
                        t.status = 'Rejected'
                        t.rejection_comment = comment
                        t.save()

                    # Log rejection
                    ActivityLog.objects.create(
                        tenant=transfers.first().tenant if transfers.exists() else None,
                        user="System",
                        action="TRANSFER_REJECT",
                        module="Asset",
                        description=f"Transfers {list(transfer_ids)} rejected. Reason: {comment}"
                    )

            return JsonResponse({
                'status': True,
                'message': f'Transfers {action.lower()} successfully',
                'toast': 'true', 'type': 'success'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)



# REQUISITION APPROVAL API
@method_decorator(csrf_exempt, name='dispatch')
class AssetRequisitionApprovalAPI(APIView):
    """
    Multi-step requisition approval:
      Step 1: Maintenance Manager approves → status = MM_Approved
      Step 2: GM / Admin approves → status = Approved

    Authorization: JWT Bearer token is decoded to resolve the acting user's
    role.  The role name is stored as role.type (lowercased) at login time,
    so we compare lower-cased values consistently.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    # Roles allowed at each approval step (lowercased to match login output)
    _MM_ROLES   = {'maintenance manager'}
    _GM_ROLES   = {'gm'}
    _ALL_APPROVER_ROLES = _MM_ROLES | _GM_ROLES

    def _get_acting_role(self, request):
        """
        Decode the Bearer JWT and return the acting user's role string
        (lowercased role.name — the display name set in the Admin Panel),
        or None if authentication fails.

        NOTE: role.name (e.g. "maintenance manager") is used for permission
        checks, NOT role.type ("user"/"admin"), because role.type is a
        generic category field while role.name is the meaningful identifier.
        """
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return None, JsonResponse({'message': 'Authentication required', 'status': False}, status=401)
        try:
            token = auth_header.split(' ')[1]
            decoded = AccessToken(token)
            user_id = decoded.get('user_id') or decoded.get('admin_user_id')
            acting_user = User.objects.select_related('role').filter(user_id=user_id).first()
            if not acting_user:
                return None, JsonResponse({'message': 'User not found', 'status': False}, status=403)
            role_name = str(acting_user.role.name).lower() if acting_user.role else ''
            return role_name, None
        except Exception:
            return None, JsonResponse({'message': 'Invalid or expired token', 'status': False}, status=401)

    def get(self, request):
        """Fetch requisitions pending approval"""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            step = request.GET.get('step')  # '1' or '2'
            qs = AssetRequisition.objects.filter(
                tenant_id=user.tenant_id
            ).select_related(
                'requested_by', 'department', 'requester_location'
            ).prefetch_related('items__asset_category', 'items__asset_model')

            if step == '1':
                qs = qs.filter(status='Pending', approval_step=1)
            elif step == '2':
                qs = qs.filter(status='MM_Approved', approval_step=2)
            else:
                qs = qs.filter(status__in=['Pending', 'MM_Approved'])

            qs = qs.order_by('-request_date')
            serializer = AssetRequisitionSerializer(qs, many=True)
            return JsonResponse({
                'result': serializer.data, 'status': True,
                'message': 'Pending requisitions fetched'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)

    def post(self, request):
        """Approve or reject a requisition (role-gated)"""
        from django.db import transaction

        # Authorisation
        acting_role, auth_error = self._get_acting_role(request)
        if auth_error:
            return auth_error

        if acting_role not in self._ALL_APPROVER_ROLES:
            return JsonResponse({
                'message': 'You do not have permission to approve or reject requisitions.',
                'status': False, 'toast': 'true', 'type': 'error'
            }, status=403)

        # Tenant scope
        acting_user, _ = _mixin.get_user(request)
        acting_tenant_id = acting_user.tenant_id if acting_user else None
        

        try:
            data = parse_request_data(request)
            requisition_id = data.get('requisition_id')
            action = data.get('action')  # 'Approve' or 'Reject'
            comment = data.get('comment', '').strip()

            if not requisition_id:
                return JsonResponse({'message': 'Requisition ID is required', 'status': False}, status=400)

            if action not in ['Approve', 'Reject']:
                return JsonResponse({'message': 'Invalid action. Must be Approve or Reject.', 'status': False}, status=400)

            if action == 'Reject' and not comment:
                return JsonResponse({
                    'message': 'Comment is mandatory when rejecting a requisition',
                    'status': False, 'toast': 'true', 'type': 'error'
                }, status=400)

            with transaction.atomic():
                qs_filter = {'pk': requisition_id}
                if acting_tenant_id:
                    qs_filter['tenant_id'] = acting_tenant_id
                req = AssetRequisition.objects.select_for_update().get(**qs_filter)

                if action == 'Approve':
                    if req.approval_step == 1 and req.status == 'Pending':
                        # Step 1: only Maintenance Manager may approve
                        if acting_role not in self._MM_ROLES:
                            return JsonResponse({
                                'message': 'Only the Maintenance Manager can approve at this stage.',
                                'status': False, 'toast': 'true', 'type': 'error'
                            }, status=400)
                        req.status = 'MM_Approved'
                        req.approval_step = 2
                        req.approval_comment = comment or 'Approved'
                        req.save()

                        ActivityLog.objects.create(
                            tenant=req.tenant,
                            user=acting_role,
                            action='REQUISITION_MM_APPROVE',
                            module='Asset',
                            record_id=req.id,
                            description=f'Requisition {req.requisition_no} approved by Maintenance Manager'
                        )

                    elif req.approval_step == 2 and req.status == 'MM_Approved':
                        # Step 2: only GM may approve
                        if acting_role not in self._GM_ROLES:
                            return JsonResponse({
                                'message': 'Only the GM can approve at this stage.',
                                'status': False, 'toast': 'true', 'type': 'error'
                            }, status=400)
                        req.status = 'Approved'
                        req.approval_step = 3
                        req.approval_comment = comment or 'Approved'
                        req.save()

                        ActivityLog.objects.create(
                            tenant=req.tenant,
                            user=acting_role,
                            action='REQUISITION_APPROVE',
                            module='Asset',
                            record_id=req.id,
                            description=f'Requisition {req.requisition_no} fully approved by GM'
                        )
                    else:
                        return JsonResponse({
                            'message': f'Requisition is not in a valid state for approval (status={req.status}, step={req.approval_step})',
                            'status': False
                        }, status=400)

                else:  # Reject — both MM and GM may reject
                    req.status = 'Rejected'
                    req.approval_comment = comment
                    req.save()

                    ActivityLog.objects.create(
                        tenant=req.tenant,
                        user=acting_role,
                        action='REQUISITION_REJECT',
                        module='Asset',
                        record_id=req.id,
                        description=f'Requisition {req.requisition_no} rejected. Reason: {comment}'
                    )

            return JsonResponse({
                'status': True,
                'message': f'Requisition {action.lower()}d successfully',
                'toast': 'true', 'type': 'success'
            })
        except AssetRequisition.DoesNotExist:
            return JsonResponse({'message': 'Requisition not found', 'status': False}, status=404)
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)


# REQUISITION CAN-APPROVE CHECK API
@method_decorator(csrf_exempt, name='dispatch')
class RequisitionCanApproveAPI(APIView):
    """
    Lightweight endpoint for the frontend to check whether the currently
    authenticated user has permission to approve / reject Asset Requisitions.

    GET /api/requisitions/can-approve/
    Response:
      { "status": true, "can_approve": true|false, "role": "<role name>" }

    The check is performed by decoding the Bearer JWT and looking up the
    user's Role.name (the display name stored in the Admin Panel, e.g.
    "Maintenance Manager" or "GM").  This is the same field used by
    AssetRequisitionApprovalAPI._get_acting_role(), so frontend and backend
    permission logic are always in sync.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    _MM_ROLES   = AssetRequisitionApprovalAPI._MM_ROLES
    _GM_ROLES   = AssetRequisitionApprovalAPI._GM_ROLES
    _ALL_APPROVER_ROLES = AssetRequisitionApprovalAPI._ALL_APPROVER_ROLES

    def get(self, request):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return JsonResponse({
                'status': True,
                'can_approve': False,
                'role': ''
            })
        try:
            token = auth_header.split(' ')[1]
            decoded = AccessToken(token)
            user_id = decoded.get('user_id') or decoded.get('admin_user_id')
            acting_user = User.objects.select_related('role').filter(user_id=user_id).first()
            if not acting_user or not acting_user.role:
                return JsonResponse({'status': True, 'can_approve': False, 'role': ''})
            role_name = str(acting_user.role.name).lower()
            can_approve = role_name in self._ALL_APPROVER_ROLES
            return JsonResponse({
                'status': True,
                'can_approve': can_approve,
                'role': role_name
            })
        except Exception:
            return JsonResponse({'status': True, 'can_approve': False, 'role': ''})


# PURCHASE ORDER HELPERS 

def _amount_to_words(amount):
    """Convert numeric amount to Indian-format words (e.g. 1,25,500 → One Lakh Twenty Five Thousand Five Hundred Rupees Only)."""
    ones = [
        '', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
        'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
        'Seventeen', 'Eighteen', 'Nineteen',
    ]
    tens_words = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']

    def below_1000(n):
        if n == 0:
            return ''
        if n < 20:
            return ones[n]
        if n < 100:
            return tens_words[n // 10] + ((' ' + ones[n % 10]) if n % 10 else '')
        return ones[n // 100] + ' Hundred' + ((' and ' + below_1000(n % 100)) if n % 100 else '')

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return 'Zero Rupees Only'

    if amount == 0:
        return 'Zero Rupees Only'

    rupees = int(amount)
    paise = round((amount - rupees) * 100)
    result = ''

    crores = rupees // 10000000
    remaining = rupees % 10000000
    if crores:
        result += below_1000(crores) + ' Crore '

    lakhs = remaining // 100000
    remaining = remaining % 100000
    if lakhs:
        result += below_1000(lakhs) + ' Lakh '

    thousands = remaining // 1000
    remaining = remaining % 1000
    if thousands:
        result += below_1000(thousands) + ' Thousand '

    if remaining:
        result += below_1000(remaining)

    result = result.strip() + ' Rupees'
    if paise:
        result += ' and ' + below_1000(paise) + ' Paise'
    result += ' Only'
    return result


def _recalculate_po_summary(po):
    """Recalculate and persist PO-level summary fields from its items."""
    from decimal import Decimal
    items = po.items.all()
    total_qty = Decimal('0')
    total_taxable = Decimal('0')
    total_cgst = Decimal('0')
    total_sgst = Decimal('0')
    total_igst = Decimal('0')

    for item in items:
        # Taxable value = qty × rate
        item.taxable_value = item.quantity * item.rate
        # Per-item tax amounts
        item.cgst_amount = (item.taxable_value * item.cgst_percent / 100).quantize(Decimal('0.01'))
        item.sgst_amount = (item.taxable_value * item.sgst_percent / 100).quantize(Decimal('0.01'))
        item.igst_amount = (item.taxable_value * item.igst_percent / 100).quantize(Decimal('0.01'))
        item.total_amount = item.taxable_value + item.cgst_amount + item.sgst_amount + item.igst_amount
        item.save(update_fields=[
            'taxable_value', 'cgst_amount', 'sgst_amount', 'igst_amount', 'total_amount'
        ])

        total_qty += item.quantity
        total_taxable += item.taxable_value
        total_cgst += item.cgst_amount
        total_sgst += item.sgst_amount
        total_igst += item.igst_amount

    grand_total = total_taxable + total_cgst + total_sgst + total_igst

    po.total_quantity = total_qty
    po.total_taxable_value = total_taxable
    po.total_cgst_amount = total_cgst
    po.total_sgst_amount = total_sgst
    po.total_igst_amount = total_igst
    po.grand_total = grand_total
    po.amount_in_words = _amount_to_words(float(grand_total))
    po.save(update_fields=[
        'total_quantity', 'total_taxable_value',
        'total_cgst_amount', 'total_sgst_amount', 'total_igst_amount',
        'grand_total', 'amount_in_words',
    ])


# PURCHASE ORDER APIs 

@method_decorator(csrf_exempt, name='dispatch')
class PurchaseOrderListCreateAPI(APIView):
    """
    GET  api/purchase-orders/       → paginated list with search/filter
    POST api/purchase-orders/       → create PO with nested items
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            pos = PurchaseOrder.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True
            ).select_related('vendor').prefetch_related('items').order_by('-created_at')

            # Search
            search = request.GET.get('search', '').strip()
            if search:
                pos = pos.filter(
                    Q(po_number__icontains=search) |
                    Q(vendor_name__icontains=search) |
                    Q(quotation_number__icontains=search)
                )

            # Workflow Filters
            workflow_status = request.GET.get('workflow_status')
            if workflow_status:
                pos = pos.filter(workflow_status=workflow_status)

            # Legacy Filters
            if request.GET.get('status'):
                pos = pos.filter(status=request.GET.get('status'))
            if request.GET.get('document_type'):
                pos = pos.filter(document_type=request.GET.get('document_type'))

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(pos, request)
            
            # If we are filtering for a specific workflow step (like for a dropdown), 
            # we likely need the full nested items.
            if workflow_status:
                serializer = PurchaseOrderSerializer(result_page, many=True)
            else:
                serializer = PurchaseOrderListSerializer(result_page, many=True)
                
            return paginator.get_paginated_response(
                serializer.data, message='Purchase Orders fetched successfully'
            )
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new Purchase Order with its line items."""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'result': None, 'status': False, 'message': 'Tenant not found'}, status=400)

            items_data = data.pop('items', [])

            with transaction.atomic():
                po = PurchaseOrder.objects.create(
                    tenant=tenant,
                    # Company Header
                    company_name=data.get('company_name', ''),
                    company_pan=data.get('company_pan', ''),
                    company_cin=data.get('company_cin', ''),
                    company_gstin=data.get('company_gstin', ''),
                    # Vendor Details
                    vendor_code=data.get('vendor_code', ''),
                    vendor_name=data.get('vendor_name', ''),
                    vendor_address=data.get('vendor_address', ''),
                    vendor_state=data.get('vendor_state', ''),
                    vendor_pin_code=data.get('vendor_pin_code', ''),
                    vendor_gstin=data.get('vendor_gstin', ''),
                    # PO Info
                    po_date=data.get('po_date') or None,
                    quotation_number=data.get('quotation_number', ''),
                    quotation_date=data.get('quotation_date') or None,
                    # Shipping Details
                    ship_to=data.get('ship_to', ''),
                    mode_of_dispatch=data.get('mode_of_dispatch', ''),
                    valid_upto=data.get('valid_upto') or None,
                    payment_terms=data.get('payment_terms', ''),
                    po_creation_date=data.get('po_creation_date') or timezone.now().date(),
                    # Terms & Conditions
                    terms_payment=data.get('terms_payment', ''),
                    terms_delivery=data.get('terms_delivery', ''),
                    terms_taxes=data.get('terms_taxes', ''),
                    terms_freight=data.get('terms_freight', ''),
                    notes=data.get('notes', ''),
                    # Approval
                    prepared_by=data.get('prepared_by', ''),
                    approved_by_name=data.get('approved_by_name', ''),
                    accepted_by=data.get('accepted_by', ''),
                    # Status & Type
                    status=data.get('status', 'Draft'),
                    document_type=data.get('document_type', 'Standard'),
                    # Asset PO fields
                    account_assignment=data.get('account_assignment', ''),
                    asset_number=data.get('asset_number', ''),
                    purchasing_organization=data.get('purchasing_organization', ''),
                    purchasing_group=data.get('purchasing_group', ''),
                    company_code=data.get('company_code', ''),
                    plant_id=data.get('plant_id', ''),
                )

                # Link vendor FK if vendor_id refers to DB id (numeric)
                vendor_fk = data.get('vendor')
                if vendor_fk:
                    try:
                        po.vendor_id = int(vendor_fk)
                        po.save(update_fields=['vendor_id'])
                    except (ValueError, TypeError):
                        pass

                # Create line items
                for idx, item in enumerate(items_data, start=1):
                    from decimal import Decimal
                    qty = Decimal(str(item.get('quantity', 0) or 0))
                    rate = Decimal(str(item.get('rate', 0) or 0))
                    cgst_pct = Decimal(str(item.get('cgst_percent', 0) or 0))
                    sgst_pct = Decimal(str(item.get('sgst_percent', 0) or 0))
                    igst_pct = Decimal(str(item.get('igst_percent', 0) or 0))
                    taxable = qty * rate
                    cgst_amt = (taxable * cgst_pct / 100).quantize(Decimal('0.01'))
                    sgst_amt = (taxable * sgst_pct / 100).quantize(Decimal('0.01'))
                    igst_amt = (taxable * igst_pct / 100).quantize(Decimal('0.01'))
                    total_amt = taxable + cgst_amt + sgst_amt + igst_amt

                    PurchaseOrderItem.objects.create(
                        tenant=tenant,
                        purchase_order=po,
                        sno=item.get('sno', idx),
                        hsn_code=item.get('hsn_code', ''),
                        item_description=item.get('item_description', ''),
                        specification=item.get('specification', ''),
                        quantity=qty,
                        unit=item.get('unit', ''),
                        rate=rate,
                        taxable_value=taxable,
                        cgst_percent=cgst_pct,
                        cgst_amount=cgst_amt,
                        sgst_percent=sgst_pct,
                        sgst_amount=sgst_amt,
                        igst_percent=igst_pct,
                        igst_amount=igst_amt,
                        total_amount=total_amt,
                    )

                # Recalculate and persist summary on parent PO
                _recalculate_po_summary(po)

                # Activity log
                ActivityLog.objects.create(
                    tenant=tenant,
                    user=data.get('prepared_by', 'System'),
                    action='CREATE',
                    module='PurchaseOrder',
                    record_id=po.id,
                    description=f'Purchase Order {po.po_number} created with {len(items_data)} item(s).'
                )

            return JsonResponse({
                'result': PurchaseOrderSerializer(po).data,
                'status': True,
                'message': f'Purchase Order {po.po_number} created successfully',
                'toast': 'true', 'type': 'success'
            }, status=201)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class PurchaseOrderDetailAPI(APIView):
    """
    GET    api/purchase-orders/<pk>/  → full PO detail with items
    PUT    api/purchase-orders/<pk>/  → update header + replace items
    DELETE api/purchase-orders/<pk>/  → soft delete
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def _get_po(self, pk, tenant_id):
        try:
            return PurchaseOrder.objects.select_related('vendor').prefetch_related('items').get(
                pk=pk, tenant_id=tenant_id, deleted_at__isnull=True
            )
        except PurchaseOrder.DoesNotExist:
            return None

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        po = self._get_po(pk, user.tenant_id)
        if not po:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Purchase Order not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        return JsonResponse({
            'result': PurchaseOrderSerializer(po).data,
            'status': True,
            'message': 'Purchase Order fetched successfully',
            'toast': 'false', 'type': 'success'
        })

    def put(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        po = self._get_po(pk, user.tenant_id)
        if not po:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Purchase Order not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        try:
            data = json.loads(request.body)
            items_data = data.pop('items', None)

            # Update scalar header fields
            scalar_fields = [
                'company_name', 'company_pan', 'company_cin', 'company_gstin',
                'vendor_name', 'vendor_address', 'vendor_state', 'vendor_pin_code',
                'vendor_gstin', 'vendor_code',
                'po_date', 'quotation_number', 'quotation_date',
                'ship_to', 'mode_of_dispatch', 'valid_upto', 'payment_terms', 'po_creation_date',
                'terms_payment', 'terms_delivery', 'terms_taxes', 'terms_freight', 'notes',
                'prepared_by', 'approved_by_name', 'accepted_by',
                'status', 'document_type',
                'account_assignment', 'asset_number',
                'purchasing_organization', 'purchasing_group', 'company_code', 'plant_id',
            ]
            with transaction.atomic():
                for field in scalar_fields:
                    if field in data:
                        val = data[field]
                        # Convert empty date strings to None
                        if val == '':
                            val = None
                        setattr(po, field, val)

                # FK vendor
                if 'vendor' in data and data['vendor']:
                    try:
                        po.vendor_id = int(data['vendor'])
                    except (ValueError, TypeError):
                        pass

                po.save()

                # Replace items if provided
                if items_data is not None:
                    tenant = po.tenant
                    po.items.all().delete()
                    from decimal import Decimal
                    for idx, item in enumerate(items_data, start=1):
                        qty = Decimal(str(item.get('quantity', 0) or 0))
                        rate = Decimal(str(item.get('rate', 0) or 0))
                        cgst_pct = Decimal(str(item.get('cgst_percent', 0) or 0))
                        sgst_pct = Decimal(str(item.get('sgst_percent', 0) or 0))
                        igst_pct = Decimal(str(item.get('igst_percent', 0) or 0))
                        taxable = qty * rate
                        cgst_amt = (taxable * cgst_pct / 100).quantize(Decimal('0.01'))
                        sgst_amt = (taxable * sgst_pct / 100).quantize(Decimal('0.01'))
                        igst_amt = (taxable * igst_pct / 100).quantize(Decimal('0.01'))
                        total_amt = taxable + cgst_amt + sgst_amt + igst_amt

                        PurchaseOrderItem.objects.create(
                            tenant=tenant,
                            purchase_order=po,
                            sno=item.get('sno', idx),
                            hsn_code=item.get('hsn_code', ''),
                            item_description=item.get('item_description', ''),
                            specification=item.get('specification', ''),
                            quantity=qty,
                            unit=item.get('unit', ''),
                            rate=rate,
                            taxable_value=taxable,
                            cgst_percent=cgst_pct,
                            cgst_amount=cgst_amt,
                            sgst_percent=sgst_pct,
                            sgst_amount=sgst_amt,
                            igst_percent=igst_pct,
                            igst_amount=igst_amt,
                            total_amount=total_amt,
                        )

                # Always recalculate summary after any update
                _recalculate_po_summary(po)

            return JsonResponse({
                'result': PurchaseOrderSerializer(po).data,
                'status': True,
                'message': 'Purchase Order updated successfully',
                'toast': 'true', 'type': 'success'
            })
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def delete(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        po = self._get_po(pk, user.tenant_id)
        if not po:
            return JsonResponse({
                'result': None, 'status': False,
                'message': 'Purchase Order not found', 'toast': 'true', 'type': 'error'
            }, status=404)
        po.deleted_at = timezone.now()
        po.save(update_fields=['deleted_at'])
        return JsonResponse({
            'result': None, 'status': True,
            'message': 'Purchase Order deleted successfully',
            'toast': 'true', 'type': 'success'
        })


@method_decorator(csrf_exempt, name='dispatch')
class GeneratePONumberAPI(APIView):
    """GET api/purchase-orders/generate-number/ → preview the next PO number."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            last = PurchaseOrder.objects.filter(tenant_id=user.tenant_id).order_by('-id').first()
            next_number = (last.id + 1) if last else 1
            preview = f'PO-{next_number:06d}'
            return JsonResponse({
                'result': {'po_number': preview},
                'status': True,
                'message': 'PO number generated'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)


# INVENTORY WORKFLOW APIs 

# PO Approve 
@method_decorator(csrf_exempt, name='dispatch')
class POApproveAPI(APIView):
    """
    PATCH api/purchase-orders/<pk>/approve/
    Transitions workflow_status: PENDING → APPROVED
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def patch(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            po = PurchaseOrder.objects.get(pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True)
        except PurchaseOrder.DoesNotExist:
            return JsonResponse({'status': False, 'message': 'PO not found'}, status=404)

        if po.workflow_status != 'PENDING':
            return JsonResponse({
                'status': False,
                'message': f'PO is already {po.workflow_status}. Only PENDING POs can be approved.'
            }, status=400)

        po.workflow_status = 'APPROVED'
        po.workflow_approved_at = timezone.now()
        po.save(update_fields=['workflow_status', 'workflow_approved_at'])

        ActivityLog.objects.create(
            tenant=po.tenant,
            user='System',
            action='PO_APPROVE',
            module='Inventory',
            record_id=po.id,
            description=f'PO {po.po_number} approved for GRN.'
        )
        return JsonResponse({
            'status': True,
            'message': f'PO {po.po_number} approved successfully',
            'result': {
                'id': po.id, 'po_number': po.po_number,
                'workflow_status': po.workflow_status,
                'workflow_approved_at': po.workflow_approved_at.isoformat() if po.workflow_approved_at else None,
            },
            'toast': 'true', 'type': 'success'
        })


# GRN APIs 
@method_decorator(csrf_exempt, name='dispatch')
class GRNListCreateAPI(APIView):
    """
    GET  api/inventory/grn/          → list all GRNs
    POST api/inventory/grn/          → create GRN (PO must be APPROVED)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            grns = GoodsReceiptNote.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True
            ).select_related('purchase_order').prefetch_related('items').order_by('-created_at')

            po_id = request.GET.get('po_id')
            if po_id:
                grns = grns.filter(purchase_order_id=po_id)

            result = []
            for grn in grns:
                result.append({
                    'id': grn.id,
                    'grn_no': grn.grn_number,
                    'po_no': grn.purchase_order.po_number if grn.purchase_order else '-',
                    'vendor': grn.vendor_name,
                    'date': grn.received_date.isoformat() if grn.received_date else None,
                    'status': grn.status,
                    'remarks': grn.remarks,
                    'items': [
                        {
                            'id': item.id,
                            'po_item_sno': item.po_item_sno,
                            'item_description': item.item_description,
                            'unit': item.unit,
                            'ordered_qty': str(item.ordered_qty),
                            'received_qty': str(item.received_qty),
                            'accepted_qty': str(item.accepted_qty),
                            'rejected_qty': str(item.rejected_qty),
                        }
                        for item in grn.items.all()
                    ]
                })
            return JsonResponse({'status': True, 'result': result, 'totalRecords': len(result)})
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)

    def post(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction as db_tx
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'status': False, 'message': 'Tenant not found'}, status=400)

            po_id = data.get('po_id')
            if not po_id:
                return JsonResponse({'status': False, 'message': 'po_id is required'}, status=400)

            try:
                po = PurchaseOrder.objects.get(pk=po_id, tenant_id=user.tenant_id, deleted_at__isnull=True)
            except PurchaseOrder.DoesNotExist:
                return JsonResponse({'status': False, 'message': 'Purchase Order not found'}, status=404)

            if po.workflow_status != 'APPROVED':
                return JsonResponse({
                    'status': False,
                    'message': 'PO must be APPROVED before creating a GRN.'
                }, status=400)

            # Prevent multiple GRNs for the same PO
            if GoodsReceiptNote.objects.filter(purchase_order=po, deleted_at__isnull=True).exists():
                return JsonResponse({
                    'status': False,
                    'message': f'A GRN has already been created for PO {po.po_number}.'
                }, status=400)

            items_data = data.get('items', [])

            with db_tx.atomic():
                grn = GoodsReceiptNote.objects.create(
                    tenant=tenant,
                    purchase_order=po,
                    vendor_name=data.get('vendor_name', po.vendor_name or ''),
                    received_by=data.get('received_by', ''),
                    received_date=data.get('received_date') or None,
                    remarks=data.get('remarks', ''),
                    status='PENDING_QC',
                )

                for item in items_data:
                    GRNItem.objects.create(
                        tenant=tenant,
                        grn=grn,
                        po_item_sno=item.get('po_item_sno', 1),
                        item_description=item.get('item_description', ''),
                        unit=item.get('unit', ''),
                        ordered_qty=item.get('ordered_qty', 0),
                        received_qty=item.get('received_qty', 0),
                        accepted_qty=0,
                        rejected_qty=0,
                    )

                ActivityLog.objects.create(
                    tenant=tenant, user=data.get('received_by', 'System'),
                    action='CREATE', module='GRN', record_id=grn.id,
                    description=f'GRN {grn.grn_number} created for PO {po.po_number}'
                )

            return JsonResponse({
                'status': True, 'message': f'GRN {grn.grn_number} created successfully',
                'result': {'id': grn.id, 'grn_number': grn.grn_number, 'status': grn.status},
                'toast': 'true', 'type': 'success'
            }, status=201)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class GRNDetailAPI(APIView):
    """GET api/inventory/grn/<pk>/"""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            grn = GoodsReceiptNote.objects.select_related('purchase_order').prefetch_related('items').get(
                pk=pk, tenant_id=user.tenant_id, deleted_at__isnull=True
            )
            result = {
                'id': grn.id,
                'grn_number': grn.grn_number,
                'po_id': grn.purchase_order_id,
                'po_number': grn.purchase_order.po_number if grn.purchase_order else '-',
                'vendor_name': grn.vendor_name,
                'received_by': grn.received_by,
                'received_date': grn.received_date.isoformat() if grn.received_date else None,
                'status': grn.status,
                'remarks': grn.remarks,
                'items': [
                    {
                        'id': item.id,
                        'po_item_sno': item.po_item_sno,
                        'item_description': item.item_description,
                        'unit': item.unit,
                        'ordered_qty': str(item.ordered_qty),
                        'received_qty': str(item.received_qty),
                        'accepted_qty': str(item.accepted_qty),
                        'rejected_qty': str(item.rejected_qty),
                    }
                    for item in grn.items.all()
                ]
            }
            return JsonResponse({'status': True, 'result': result})
        except GoodsReceiptNote.DoesNotExist:
            return JsonResponse({'status': False, 'message': 'GRN not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# QC APIs 
@method_decorator(csrf_exempt, name='dispatch')
class QCInspectAPI(APIView):
    """
    GET  api/inventory/qc/?grn_id=<id>  → list QC records (optionally filter by GRN)
    POST api/inventory/qc/              → submit QC inspection (GRN must be PENDING_QC)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            qs = QCInspection.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True
            ).select_related('grn').prefetch_related('items__grn_item').order_by('-created_at')

            grn_id = request.GET.get('grn_id')
            if grn_id:
                qs = qs.filter(grn_id=grn_id)

            result = []
            for qc in qs:
                result.append({
                    'id': qc.id,
                    'qc_number': qc.qc_number,
                    'grn_id': qc.grn_id,
                    'grn_number': qc.grn.grn_number if qc.grn else '-',
                    'inspected_by': qc.inspected_by,
                    'inspection_date': qc.inspection_date.isoformat() if qc.inspection_date else None,
                    'status': qc.status,
                    'remarks': qc.remarks,
                    'items': [
                        {
                            'id': qi.id,
                            'grn_item_id': qi.grn_item_id,
                            'item_description': qi.grn_item.item_description,
                            'accepted_qty': str(qi.accepted_qty),
                            'rejected_qty': str(qi.rejected_qty),
                            'item_status': qi.item_status,
                        }
                        for qi in qc.items.all()
                    ]
                })
            return JsonResponse({'status': True, 'result': result, 'totalRecords': len(result)})
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)

    def post(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction as db_tx
        from decimal import Decimal
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'status': False, 'message': 'Tenant not found'}, status=400)

            grn_id = data.get('grn_id')
            if not grn_id:
                return JsonResponse({'status': False, 'message': 'grn_id is required'}, status=400)

            try:
                grn = GoodsReceiptNote.objects.prefetch_related('items').get(
                    pk=grn_id, tenant_id=user.tenant_id, deleted_at__isnull=True
                )
            except GoodsReceiptNote.DoesNotExist:
                return JsonResponse({'status': False, 'message': 'GRN not found'}, status=404)

            if grn.status != 'PENDING_QC':
                return JsonResponse({
                    'status': False,
                    'message': 'QC can only be performed on GRNs with status PENDING_QC.'
                }, status=400)

            items_data = data.get('items', [])

            # Validate: accepted + rejected = received for each item
            for item_d in items_data:
                grn_item_id = item_d.get('grn_item_id')
                try:
                    grn_item = grn.items.get(id=grn_item_id)
                except GRNItem.DoesNotExist:
                    return JsonResponse({'status': False, 'message': f'GRN item {grn_item_id} not found in this GRN'}, status=400)

                acc = Decimal(str(item_d.get('accepted_qty', 0)))
                rej = Decimal(str(item_d.get('rejected_qty', 0)))
                recv = grn_item.received_qty

                if (acc + rej) != recv:
                    return JsonResponse({
                        'status': False,
                        'message': f'Item "{grn_item.item_description}": accepted_qty + rejected_qty must equal received_qty ({recv}).'
                    }, status=400)

            with db_tx.atomic():
                # Determine overall QC status
                total_acc = Decimal('0')
                total_recv = Decimal('0')
                for item_d in items_data:
                    total_acc += Decimal(str(item_d.get('accepted_qty', 0)))
                    grn_item = grn.items.get(id=item_d['grn_item_id'])
                    total_recv += grn_item.received_qty

                if total_acc == 0:
                    overall_status = 'FAIL'
                elif total_acc == total_recv:
                    overall_status = 'PASS'
                else:
                    overall_status = 'PARTIAL'

                qc = QCInspection.objects.create(
                    tenant=tenant,
                    grn=grn,
                    inspected_by=data.get('inspected_by', ''),
                    inspection_date=data.get('inspection_date') or None,
                    remarks=data.get('remarks', ''),
                    status=overall_status,
                )

                for item_d in items_data:
                    grn_item = grn.items.get(id=item_d['grn_item_id'])
                    acc = Decimal(str(item_d.get('accepted_qty', 0)))
                    rej = Decimal(str(item_d.get('rejected_qty', 0)))
                    item_status = 'PASS' if acc > 0 else 'FAIL'

                    QCItem.objects.create(
                        tenant=tenant,
                        qc_inspection=qc,
                        grn_item=grn_item,
                        accepted_qty=acc,
                        rejected_qty=rej,
                        item_status=item_status,
                    )

                    # Update GRN item accepted/rejected qtys
                    grn_item.accepted_qty = acc
                    grn_item.rejected_qty = rej
                    grn_item.save(update_fields=['accepted_qty', 'rejected_qty'])

                    # Update InventoryStock: add accepted qty
                    if acc > 0:
                        stock, _ = InventoryStock.objects.get_or_create(
                            grn_item=grn_item,
                            defaults={'tenant': tenant, 'total_accepted': 0, 'total_issued': 0}
                        )
                        stock.total_accepted = (stock.total_accepted or 0) + acc
                        stock.save(update_fields=['total_accepted'])

                # Mark GRN as QC_COMPLETED
                grn.status = 'QC_COMPLETED'
                grn.save(update_fields=['status'])

                ActivityLog.objects.create(
                    tenant=tenant, user=data.get('inspected_by', 'System'),
                    action='QC_INSPECT', module='QC', record_id=qc.id,
                    description=f'QC {qc.qc_number} submitted for GRN {grn.grn_number}. Status: {overall_status}'
                )

            return JsonResponse({
                'status': True,
                'message': f'QC {qc.qc_number} submitted. Overall status: {overall_status}',
                'result': {'id': qc.id, 'qc_number': qc.qc_number, 'status': overall_status},
                'toast': 'true', 'type': 'success'
            }, status=201)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# Stock API
@method_decorator(csrf_exempt, name='dispatch')
class InventoryStockAPI(APIView):
    """
    GET api/inventory/stock/    → list all available stock items (accepted - issued)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            stocks = InventoryStock.objects.filter(
                tenant_id=user.tenant_id
            ).select_related('grn_item__grn__purchase_order')

            result = []
            for stock in stocks:
                avail = float(stock.total_accepted) - float(stock.total_issued)
                if avail > 0:
                    grn_item = stock.grn_item
                    result.append({
                        'stock_id': stock.id,
                        'grn_item_id': grn_item.id,
                        'item_description': grn_item.item_description,
                        'unit': grn_item.unit,
                        'grn_number': grn_item.grn.grn_number if grn_item.grn else '-',
                        'po_number': grn_item.grn.purchase_order.po_number if grn_item.grn and grn_item.grn.purchase_order else '-',
                        'total_accepted': str(stock.total_accepted),
                        'total_issued': str(stock.total_issued),
                        'available_qty': str(avail),
                    })
            return JsonResponse({'status': True, 'result': result, 'totalRecords': len(result)})
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# GI APIs 
@method_decorator(csrf_exempt, name='dispatch')
class GoodsIssueListCreateAPI(APIView):
    """
    GET  api/inventory/gi/   → list all GI records
    POST api/inventory/gi/   → create GI (validates available stock)
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        try:
            issues = GoodsIssue.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True
            ).select_related('grn_item__grn').order_by('-created_at')

            result = []
            for gi in issues:
                result.append({
                    'id': gi.id,
                    'gi_no': gi.gi_number,
                    'grn_no': gi.grn_item.grn.grn_number if gi.grn_item and gi.grn_item.grn else '-',
                    'item': gi.grn_item.item_description if gi.grn_item else '-',
                    'qty': str(gi.issued_qty),
                    'issued_to': gi.issued_to,
                    'issue_to_type': gi.issue_to_type,
                    'asset_type': gi.asset_type,
                    'purpose': gi.purpose,
                    'date': gi.issue_date.isoformat() if gi.issue_date else None,
                    'remarks': gi.remarks,
                })
            return JsonResponse({'status': True, 'result': result, 'totalRecords': len(result)})
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)

    def post(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction as db_tx
        from decimal import Decimal
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'status': False, 'message': 'Tenant not found'}, status=400)

            grn_item_id = data.get('grn_item_id')
            if not grn_item_id:
                return JsonResponse({'status': False, 'message': 'grn_item_id is required'}, status=400)

            try:
                grn_item = GRNItem.objects.select_related('grn').get(pk=grn_item_id, tenant_id=user.tenant_id)
            except GRNItem.DoesNotExist:
                return JsonResponse({'status': False, 'message': 'GRN item not found'}, status=404)

            # Ensure QC completed
            if grn_item.grn.status != 'QC_COMPLETED':
                return JsonResponse({
                    'status': False,
                    'message': 'QC required before issuing goods. GRN status must be QC_COMPLETED.'
                }, status=400)

            try:
                stock = InventoryStock.objects.get(grn_item=grn_item)
            except InventoryStock.DoesNotExist:
                return JsonResponse({'status': False, 'message': 'No stock found for this item. QC may not have been completed.'}, status=400)

            issue_qty = Decimal(str(data.get('issued_qty', 0)))
            avail = stock.total_accepted - stock.total_issued

            if issue_qty <= 0:
                return JsonResponse({'status': False, 'message': 'Issued quantity must be greater than 0.'}, status=400)

            if issue_qty > avail:
                return JsonResponse({
                    'status': False,
                    'message': f'Insufficient stock. Available: {avail}, Requested: {issue_qty}'
                }, status=400)

            with db_tx.atomic():
                gi = GoodsIssue.objects.create(
                    tenant=tenant,
                    grn_item=grn_item,
                    stock=stock,
                    issued_qty=issue_qty,
                    issued_to=data.get('issued_to', ''),
                    issue_to_type=data.get('issue_to_type', ''),
                    asset_type=data.get('asset_type', ''),
                    purpose=data.get('purpose', ''),
                    issued_by=data.get('issued_by', ''),
                    issue_date=data.get('issue_date') or None,
                    remarks=data.get('remarks', ''),
                )

                # Deduct from stock
                stock.total_issued = stock.total_issued + issue_qty
                stock.save(update_fields=['total_issued'])

                ActivityLog.objects.create(
                    tenant=tenant, user=data.get('issued_by', 'System'),
                    action='GI_ISSUE', module='GI', record_id=gi.id,
                    description=f'GI {gi.gi_number}: issued {issue_qty} of "{grn_item.item_description}"'
                )

            return JsonResponse({
                'status': True,
                'message': f'Goods Issue {gi.gi_number} created. Stock updated.',
                'result': {
                    'id': gi.id, 'gi_number': gi.gi_number,
                    'available_after': str(avail - issue_qty)
                },
                'toast': 'true', 'type': 'success'
            }, status=201)
        except Exception as e:
            return JsonResponse({'status': False, 'message': str(e)}, status=400)


# PURCHASE REQUISITION (ASSET) APIs 

@method_decorator(csrf_exempt, name='dispatch')
class PurchaseRequisitionListCreateAPI(APIView):
    """
    GET  api/asset-purchase-requisitions/   → paginated list with search/filter
    POST api/asset-purchase-requisitions/   → create a new Purchase Requisition
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            prs = PurchaseRequisition.objects.filter(
                tenant_id=user.tenant_id,
                deleted_at__isnull=True
            ).select_related('department', 'asset', 'asset_type', 'preferred_vendor').order_by('-created_at')

            # Search
            search = request.GET.get('search', '').strip()
            if search:
                prs = prs.filter(
                    Q(pr_number__icontains=search) |
                    Q(requestor_name__icontains=search) |
                    Q(asset_name__icontains=search) |
                    Q(budget_code__icontains=search)
                )

            # Filter by status
            status_filter = request.GET.get('status')
            if status_filter:
                prs = prs.filter(status=status_filter)

            paginator = MasterPagination()
            result_page = paginator.paginate_queryset(prs, request)

            result = []
            for pr in result_page:
                result.append({
                    'id': pr.id,
                    'pr_number': pr.pr_number,
                    'requestor_name': pr.requestor_name,
                    'department': pr.department.name if pr.department else None,
                    'department_id': pr.department_id,
                    'contact_details': pr.contact_details,
                    'date_of_request': pr.date_of_request.isoformat() if pr.date_of_request else None,
                    # Asset Details
                    'asset_id': pr.asset_id,
                    'asset_tag': pr.asset.asset_tag if pr.asset else None,
                    'asset_name': pr.asset_name,
                    'asset_type_id': pr.asset_type_id,
                    'asset_type': pr.asset_type.name if pr.asset_type else None,
                    'quantity_required': pr.quantity_required,
                    'specifications': pr.specifications,
                    'serial_number_of_replaced': pr.serial_number_of_replaced,
                    # Purpose
                    'reason_for_purchase': pr.reason_for_purchase,
                    'expected_usage': pr.expected_usage,
                    # Financial
                    'estimated_cost_per_unit': str(pr.estimated_cost_per_unit),
                    'total_estimated_cost': str(pr.total_estimated_cost),
                    'budget_code': pr.budget_code,
                    'preferred_vendor_id': pr.preferred_vendor_id,
                    'preferred_vendor': pr.preferred_vendor.name if pr.preferred_vendor else None,
                    'preferred_vendor_name': pr.preferred_vendor_name,
                    # Delivery
                    'delivery_address': pr.delivery_address,
                    'responsible_person': pr.responsible_person,
                    # Status
                    'status': pr.status,
                    'priority': pr.priority,
                    'notes': pr.notes,
                    'created_at': pr.created_at.isoformat(),
                })

            return paginator.get_paginated_response(
                result, message='Purchase Requisitions fetched successfully'
            )
        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)

    def post(self, request):
        """Create a new Purchase Requisition."""
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        try:
            data = json.loads(request.body)
            tenant = Tenant.objects.filter(id=user.tenant_id).first()
            if not tenant:
                return JsonResponse({'status': False, 'message': 'Tenant not found'}, status=400)

            with transaction.atomic():
                pr = PurchaseRequisition(
                    tenant=tenant,
                    # 1. Requestor
                    requestor_name=data.get('requestor_name', ''),
                    contact_details=data.get('contact_details', ''),
                    date_of_request=data.get('date_of_request') or None,
                    # 2. Asset Details
                    asset_name=data.get('asset_name', ''),
                    quantity_required=int(data.get('quantity_required', 1) or 1),
                    specifications=data.get('specifications', ''),
                    serial_number_of_replaced=data.get('serial_number_of_replaced', ''),
                    # 3. Purpose
                    reason_for_purchase=data.get('reason_for_purchase', ''),
                    expected_usage=data.get('expected_usage', ''),
                    # 4. Financial
                    estimated_cost_per_unit=data.get('estimated_cost_per_unit', 0) or 0,
                    budget_code=data.get('budget_code', ''),
                    preferred_vendor_name=data.get('preferred_vendor_name', ''),
                    # 5. Delivery
                    delivery_address=data.get('delivery_address', ''),
                    responsible_person=data.get('responsible_person', ''),
                    # Status
                    status=data.get('status', 'Draft'),
                    priority=data.get('priority', 'Medium'),
                    notes=data.get('notes', ''),
                )

                # FKs
                dept_id = data.get('department')
                if dept_id:
                    try:
                        from core.models import Department as DeptModel
                        pr.department_id = int(dept_id)
                    except (ValueError, TypeError):
                        pass

                asset_id = data.get('asset')
                if asset_id:
                    try:
                        pr.asset_id = int(asset_id)
                    except (ValueError, TypeError):
                        pass

                asset_type_id = data.get('asset_type')
                if asset_type_id:
                    try:
                        pr.asset_type_id = int(asset_type_id)
                    except (ValueError, TypeError):
                        pass

                vendor_id = data.get('preferred_vendor')
                if vendor_id:
                    try:
                        pr.preferred_vendor_id = int(vendor_id)
                    except (ValueError, TypeError):
                        pass

                pr.save()

                ActivityLog.objects.create(
                    tenant=tenant,
                    user=pr.requestor_name or 'System',
                    action='CREATE',
                    module='PurchaseRequisition',
                    record_id=pr.id,
                    description=f'Purchase Requisition {pr.pr_number} created for {pr.asset_name}.'
                )

            return JsonResponse({
                'result': {'id': pr.id, 'pr_number': pr.pr_number},
                'status': True,
                'message': f'Purchase Requisition {pr.pr_number} created successfully',
                'toast': 'true', 'type': 'success'
            }, status=201)

        except Exception as e:
            return JsonResponse({
                'result': None, 'status': False,
                'message': str(e), 'toast': 'true', 'type': 'error'
            }, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class PurchaseRequisitionDetailAPI(APIView):
    """
    GET    api/asset-purchase-requisitions/<pk>/  → full PR detail
    PUT    api/asset-purchase-requisitions/<pk>/  → update PR
    DELETE api/asset-purchase-requisitions/<pk>/  → soft delete
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def _get_pr(self, pk, tenant_id):
        try:
            return PurchaseRequisition.objects.select_related(
                'department', 'asset', 'asset_type', 'preferred_vendor'
            ).get(pk=pk, tenant_id=tenant_id, deleted_at__isnull=True)
        except PurchaseRequisition.DoesNotExist:
            return None

    def _serialize(self, pr):
        return {
            'id': pr.id,
            'pr_number': pr.pr_number,
            'requestor_name': pr.requestor_name,
            'department': pr.department.name if pr.department else None,
            'department_id': pr.department_id,
            'contact_details': pr.contact_details,
            'date_of_request': pr.date_of_request.isoformat() if pr.date_of_request else None,
            'asset_id': pr.asset_id,
            'asset_tag': pr.asset.asset_tag if pr.asset else None,
            'asset_name': pr.asset_name,
            'asset_type_id': pr.asset_type_id,
            'asset_type': pr.asset_type.name if pr.asset_type else None,
            'quantity_required': pr.quantity_required,
            'specifications': pr.specifications,
            'serial_number_of_replaced': pr.serial_number_of_replaced,
            'reason_for_purchase': pr.reason_for_purchase,
            'expected_usage': pr.expected_usage,
            'estimated_cost_per_unit': str(pr.estimated_cost_per_unit),
            'total_estimated_cost': str(pr.total_estimated_cost),
            'budget_code': pr.budget_code,
            'preferred_vendor_id': pr.preferred_vendor_id,
            'preferred_vendor': pr.preferred_vendor.name if pr.preferred_vendor else None,
            'preferred_vendor_name': pr.preferred_vendor_name,
            'delivery_address': pr.delivery_address,
            'responsible_person': pr.responsible_person,
            'status': pr.status,
            'priority': pr.priority,
            'notes': pr.notes,
            'created_at': pr.created_at.isoformat(),
            'updated_at': pr.updated_at.isoformat(),
        }

    def get(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        pr = self._get_pr(pk, user.tenant_id)
        if not pr:
            return JsonResponse({'result': None, 'status': False, 'message': 'Purchase Requisition not found'}, status=404)
        return JsonResponse({'result': self._serialize(pr), 'status': True, 'message': 'PR fetched successfully'})

    def put(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        from django.db import transaction
        pr = self._get_pr(pk, user.tenant_id)
        if not pr:
            return JsonResponse({'result': None, 'status': False, 'message': 'Purchase Requisition not found'}, status=404)
        try:
            data = json.loads(request.body)
            scalar_fields = [
                'requestor_name', 'contact_details', 'date_of_request',
                'asset_name', 'quantity_required', 'specifications', 'serial_number_of_replaced',
                'reason_for_purchase', 'expected_usage',
                'estimated_cost_per_unit', 'budget_code', 'preferred_vendor_name',
                'delivery_address', 'responsible_person',
                'status', 'priority', 'notes',
            ]
            with transaction.atomic():
                for field in scalar_fields:
                    if field in data:
                        val = data[field]
                        if val == '':
                            val = None
                        setattr(pr, field, val)

                # FK updates
                if 'department' in data and data['department']:
                    try:
                        pr.department_id = int(data['department'])
                    except (ValueError, TypeError):
                        pass

                if 'asset' in data:
                    try:
                        pr.asset_id = int(data['asset']) if data['asset'] else None
                    except (ValueError, TypeError):
                        pass

                if 'asset_type' in data:
                    try:
                        pr.asset_type_id = int(data['asset_type']) if data['asset_type'] else None
                    except (ValueError, TypeError):
                        pass

                if 'preferred_vendor' in data:
                    try:
                        pr.preferred_vendor_id = int(data['preferred_vendor']) if data['preferred_vendor'] else None
                    except (ValueError, TypeError):
                        pass

                pr.save()

            return JsonResponse({
                'result': self._serialize(pr), 'status': True,
                'message': 'Purchase Requisition updated successfully',
                'toast': 'true', 'type': 'success'
            })
        except Exception as e:
            return JsonResponse({'result': None, 'status': False, 'message': str(e)}, status=400)

    def delete(self, request, pk):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        pr = self._get_pr(pk, user.tenant_id)
        if not pr:
            return JsonResponse({'result': None, 'status': False, 'message': 'Purchase Requisition not found'}, status=404)
        pr.deleted_at = timezone.now()
        pr.save(update_fields=['deleted_at'])
        return JsonResponse({
            'result': None, 'status': True,
            'message': 'Purchase Requisition deleted successfully',
            'toast': 'true', 'type': 'success'
        })


@method_decorator(csrf_exempt, name='dispatch')
class GeneratePRNumberAPI(APIView):
    """GET api/asset-purchase-requisitions/generate-number/ → preview next PR number."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        user, error_response = _mixin.get_user(request)
        if error_response:
            return JsonResponse({'result': None, 'status': False, 'message': 'Authentication required'}, status=401)
        try:
            last = PurchaseRequisition.objects.filter(tenant_id=user.tenant_id).order_by('-id').first()
            next_number = (last.id + 1) if last else 1
            preview = f'PR-{next_number:06d}'
            return JsonResponse({
                'result': {'pr_number': preview},
                'status': True,
                'message': 'PR number generated'
            })
        except Exception as e:
            return JsonResponse({'message': str(e), 'status': False}, status=400)