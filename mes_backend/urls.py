"""
URL configuration for mes_backend project.

The urlpatterns list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from core.api.admin_auth_api import AdminLoginAPI, AdminRefreshTokenAPI
from core.api.user_auth_api import UserLoginAPI, UserRefreshTokenAPI, UserSessionCheckAPI
from core.api.unified_auth_api import UnifiedLoginAPI
from core.api.logout_api import AdminLogoutAPI, UserLogoutAPI
from core.api.admin_password_api import (
    AdminForgetPasswordAPI,
    AdminResetPasswordAPI,
    AdminChangePasswordAPI,
)
from core.api.user_list_api import UserListAPI
from core.api.user_password_api import (
    UserForgetPasswordAPI,
    UserResetPasswordAPI,
    UserChangePasswordAPI,
)
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList,DefectCategoryMasAPI,GetDefectCategoryList,DefectCategoryMasDetailAPI,DefectMasAPI,GetDefectList,DefectMasDetailAPI,RackMasAPI,GetRackList,RackMasDetailAPI
from apps.voice_assistant.views import VoiceExecuteAPI
# from apps.client_user.api.common.masters import company_list_create, company_detail
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI, ColorListCreateAPI, ColorDetailAPI, SizeListCreateAPI, SizeDetailAPI, SizeGroupListCreateAPI, SizeGroupDetailAPI, PartyListCreateAPI, PartyDetailAPI, CurrencyListCreateAPI, CurrencyDetailAPI, HsnListCreateAPI, HsnDetailAPI, UomListCreateAPI, UomDetailAPI

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList
from apps.client_user.api.fabric.fab_grn import getFabGrnListApi

# from apps.client_user.api.fabric.fab_grn import getFabricGrn
from apps.client_user.api.fabric.fab_grn import getGrnDetails, updateGrnDetails,  getGrnRolls, saveRackAllocation

from apps.client_user.api.fabric.qc_insepction import get_inspection_init,save_inspection,FabricInsepctionDetailAPI

from apps.client_user.api.fabric.bundle_qc_insepction import get_cutting_inspection_init,save_cutting_inspection,CuttingInsepctionDetailAPI


from apps.client_user.api.fabric.cutting import getMarkerCreation ,UpdateMarkerMas, getCuttingMarkerList, getCutPlanList,  getOrderDetailsAndFirstMarker, getPoNosForStyle, getPriorotyNoList, getOrderDetailsAndFirstPly

from apps.maintanance.api.asset_api import (
    AssetListCreateAPI, AssetDetailAPI,
    AssetCategoryListAPI, AssetModelListAPI, VendorListAPI,
    LocationListAPI, DepartmentListAPI, UserListAPI, UserDetailAPI,
    GenerateAssetTagAPI, GenerateQRCodeAPI, FetchQRCodeAPI,
    AssetDocumentUploadAPI, AssetDocumentDeleteAPI,
    CalculateDepreciationAPI, DepreciationHistoryAPI,
    ValidatePurchaseOrderAPI, AssetBulkUploadAPI, AssetReportAPI,
    AssetTransferAPI, AssetTransferDetailAPI,
    AssetRequisitionAPI, AssetRequisitionDetailAPI,
    AvailableAssetListAPI, AssetAllocationAPI, AssetTransferApprovalAPI,

    AssetRequisitionApprovalAPI,
    PurchaseOrderListCreateAPI, PurchaseOrderDetailAPI, GeneratePONumberAPI,

    # Inventory Workflow
    POApproveAPI,
    GRNListCreateAPI, GRNDetailAPI,
    QCInspectAPI,
    InventoryStockAPI,
    GoodsIssueListCreateAPI,

    # Purchase Requisition (Asset)
    PurchaseRequisitionListCreateAPI, PurchaseRequisitionDetailAPI, GeneratePRNumberAPI,
)

from apps.maintanance.api.master_api import (
    ModelNumberMasterListCreateAPI, ModelNumberMasterDetailAPI,
    LocationMasterListCreateAPI, LocationMasterDetailAPI,
    DepartmentMasterListCreateAPI, DepartmentMasterDetailAPI,
    ModelNumberBulkUploadAPI, LocationBulkUploadAPI,
    AMCContractListCreateAPI, AMCContractDetailAPI,
    AMCMachineMappingListCreateAPI, AMCMachineMappingDetailAPI,
    AMCLookupBySerialAPI,
    DepreciationMasterListCreateAPI, DepreciationMasterDetailAPI,
    CategoryMasterListCreateAPI, CategoryMasterDetailAPI,
    ActivityLogListAPI
)
from core.api.client_user_list_api import ClientUserListAPI
from core.api.admin_user_detail_api import AdminUserDetailAPI
from core.api.admin_user_detail_api import AdminUserBulkDeleteAPI
from core.api.admin_normal_user_api import AdminNormalUserDetailAPI
from core.api.admin_normal_user_api import AdminBulkUserDeleteAPI

from apps.maintanance.api.maintenance_api import (
    MaintenanceRequestListCreateAPI,
    MaintenanceRequestDetailAPI,
    MaintenanceRequestAssignAPI,
    MaintenanceRequestStatusAPI,
    MaintenanceRequestLogsAPI,
    MaintenanceRequestCloseAPI,
    MaintenancePartsUsageAPI,
    MaintenanceAttachmentAPI,
    MaintenanceHistoryAPI,
    TechnicianListAPI,
    SparePartListAPI,
)

from apps.maintanance.api.scheduler_api import (
    MaintenanceScheduleListCreateAPI,
    MaintenanceScheduleDetailAPI,
    ScheduleLogsAPI,
    AllScheduleLogsAPI,
    RunSchedulerNowAPI,
    ScheduleAlertAPI,
)

urlpatterns = [
    # Django Admin Panel
    path("django-admin/", admin.site.urls),

    # Unified Login (Single endpoint for all user types)
    path("api/login/", UnifiedLoginAPI.as_view(), name="unified-login"),
    path("api/admin/user-list/", UserListAPI.as_view() , name="user-list"),
    # Admin Auth
    path("api/admin/login/", AdminLoginAPI.as_view(), name="admin-login"),
    path("api/admin/logout/", AdminLogoutAPI.as_view(), name="admin-logout"),

    # User Auth
    path("api/user/login/", UserLoginAPI.as_view(), name="user-login"),
    path("api/user/logout/", UserLogoutAPI.as_view(), name="user-logout"),

    # refresh tokens
    path("api/admin/refresh-token/", AdminRefreshTokenAPI.as_view()),
    path("api/user/refresh-token/", UserRefreshTokenAPI.as_view()),
    
    # Session check (for detecting logged in elsewhere)
    # path("api/user/session-check/", UserSessionCheckAPI.as_view()),

    # Password management
    path("api/admin/forgetpassword/", AdminForgetPasswordAPI.as_view()),
    path("api/admin/reset-password/", AdminResetPasswordAPI.as_view()),
    path("api/admin/change-password/", AdminChangePasswordAPI.as_view()),

    path("api/user/forgetpassword/", UserForgetPasswordAPI.as_view()),
    path("api/user/reset-password/", UserResetPasswordAPI.as_view()),
    path("api/user/change-password/", UserChangePasswordAPI.as_view()),

    # Company Master
    path("api/company/", CompanyListCreateAPI.as_view(), name="company-list-create"),
    path("api/company/<int:pk>/", CompanyDetailAPI.as_view(), name="company-detail"),

    # Color Master
    path("api/color/", ColorListCreateAPI.as_view(), name="color-list-create"),
    path("api/color/<int:pk>/", ColorDetailAPI.as_view(), name="color-detail"),

    path("api/admin/client-user-list/", ClientUserListAPI.as_view()),
    path("api/admin/user-detail/<int:pk>/", AdminUserDetailAPI.as_view(), name="admin-user-detail"),
    path("api/admin/user-bulk-delete/", AdminUserBulkDeleteAPI.as_view()),
    path('api/admin/normal-user/bulk-delete/', AdminBulkUserDeleteAPI.as_view()),
    path("api/admin/normal-user/<int:pk>/", AdminNormalUserDetailAPI.as_view()),
    # fabric masters
    # fabric masters
    
    path("api/fabric-godown", FabricGodownMasAPI.as_view()),
    path("api/fabric-godown/list", GetFabricGodownList.as_view()),
    path("api/fabric-godown/<int:id>/", FabricGodownMasDetailAPI.as_view()),

    # fabric masters
    # fabric masters


    # common masters
    # common masters


    # Size Master
    path("api/size/", SizeListCreateAPI.as_view(), name="size-list-create"),
    path("api/size/<int:pk>/", SizeDetailAPI.as_view(), name="size-detail"),

    # Size Group Master
    path("api/size-group/", SizeGroupListCreateAPI.as_view(), name="size-group-list-create"),
    path("api/size-group/<int:pk>/", SizeGroupDetailAPI.as_view(), name="size-group-detail"),

    # Party Master
    path("api/party/", PartyListCreateAPI.as_view(), name="party-list-create"),
    path("api/party/<int:pk>/", PartyDetailAPI.as_view(), name="party-detail"),

    # Currency Master
    path("api/currency/", CurrencyListCreateAPI.as_view(), name="currency-list-create"),
    path("api/currency/<int:pk>/", CurrencyDetailAPI.as_view(), name="currency-detail"),

    # HSN Master
    path("api/hsn/", HsnListCreateAPI.as_view(), name="hsn-list-create"),
    path("api/hsn/<int:pk>/", HsnDetailAPI.as_view(), name="hsn-detail"),

    # UOM Master
    path("api/uom/", UomListCreateAPI.as_view(), name="uom-list-create"),
    path("api/uom/<int:pk>/", UomDetailAPI.as_view(), name="uom-detail"),

    # common masters
    # common masters

    # fabric_trans
    # fabric_trans

# eliminated from module

    # path("api/fab_po/list/", getFabPoListApi.as_view()), 
    # path("api/fab_po/info/<int:fab_po_id>/", FabPoDetails.as_view()),
    
# eliminated from module


    path("api/fab_grn/list/", getFabGrnListApi.as_view()),
    path("api/fab_grn/<int:fab_grn_id>/", getGrnDetails.as_view()),
    path("api/fab_grn/update/", updateGrnDetails.as_view()),
    path("api/get_grn_rolls/<int:grn_id>/", getGrnRolls.as_view()),

    # Voice Assistant (validation-driven transaction execution)
    path("api/voice/execute/", VoiceExecuteAPI.as_view(), name="voice-execute"),

    
    # Asset CRUD
    path("api/assets/", AssetListCreateAPI.as_view(), name="asset-list-create"),
    path("api/assets/<int:pk>/", AssetDetailAPI.as_view(), name="asset-detail"),

    # Supporting APIs
    path("api/asset-categories/", AssetCategoryListAPI.as_view(), name="asset-category-list"),
    path("api/asset-models/", AssetModelListAPI.as_view(), name="asset-model-list"),
    path("api/asset-vendors/", VendorListAPI.as_view(), name="asset-vendor-list"),
    path("api/asset-locations/", LocationListAPI.as_view(), name="asset-location-list"),
    path("api/asset-departments/", DepartmentListAPI.as_view(), name="asset-department-list"),
    path("api/asset-users/", UserListAPI.as_view(), name="asset-user-list"),
    path("api/asset-users/<int:pk>/", UserDetailAPI.as_view(), name="asset-user-detail"),
    path("api/user-master/<int:pk>/", UserDetailAPI.as_view(), name="user-master-detail"),

    # Utility APIs
    path("api/assets/generate-tag/", GenerateAssetTagAPI.as_view(), name="asset-generate-tag"),
    path("api/assets/<int:pk>/generate-qr/", GenerateQRCodeAPI.as_view(), name="asset-generate-qr"),
    path("api/assets/<int:pk>/qr-code/", FetchQRCodeAPI.as_view(), name="asset-fetch-qr"),
    path("api/assets/<int:pk>/documents/", AssetDocumentUploadAPI.as_view(), name="asset-document-upload"),
    path("api/assets/<int:pk>/documents/<int:doc_id>/", AssetDocumentDeleteAPI.as_view(), name="asset-document-delete"),

    # Depreciation APIs
    path("api/assets/<int:pk>/depreciation/calculate/", CalculateDepreciationAPI.as_view(), name="asset-depreciation-calculate"),
    path("api/assets/<int:pk>/depreciation/history/", DepreciationHistoryAPI.as_view(), name="asset-depreciation-history"),

    # PO Validation
    path("api/assets/validate-po/", ValidatePurchaseOrderAPI.as_view(), name="asset-validate-po"),

    # Bulk Upload
    path("api/assets/bulk-upload/", AssetBulkUploadAPI.as_view(), name="asset-bulk-upload"),

    # Asset Reports
    path("api/assets/report/", AssetReportAPI.as_view(), name="asset-report"),



    # Asset Transfer
    path("api/transfers/", AssetTransferAPI.as_view(), name="asset-transfer"),
    path("api/transfers/<int:pk>/", AssetTransferDetailAPI.as_view(), name="asset-transfer-detail"),

    # Asset Requisition
    path("api/requisitions/", AssetRequisitionAPI.as_view(), name="asset-requisition"),
    path("api/requisitions/<int:pk>/", AssetRequisitionDetailAPI.as_view(), name="asset-requisition-detail"),

    # Stock Allocation
    path("api/assets/available/", AvailableAssetListAPI.as_view(), name="asset-available-list"),
    path("api/assets/allocate/", AssetAllocationAPI.as_view(), name="asset-allocate"),


    # Transfer Approval
    path("api/transfers/pending/", AssetTransferApprovalAPI.as_view(), name="asset-transfer-pending"),
    path("api/transfers/approval/", AssetTransferApprovalAPI.as_view(), name="asset-transfer-approval"),

    # Requisition Approval
    path("api/requisitions/approval/", AssetRequisitionApprovalAPI.as_view(), name="asset-requisition-approval"),

    # Purchase Order CRUD
    path("api/purchase-orders/", PurchaseOrderListCreateAPI.as_view(), name="purchase-order-list-create"),
    path("api/purchase-orders/generate-number/", GeneratePONumberAPI.as_view(), name="purchase-order-generate-number"),
    path("api/purchase-orders/<int:pk>/approve/", POApproveAPI.as_view(), name="purchase-order-approve"),
    path("api/purchase-orders/<int:pk>/", PurchaseOrderDetailAPI.as_view(), name="purchase-order-detail"),

    # Purchase Requisition (Asset) CRUD
    path("api/asset-purchase-requisitions/", PurchaseRequisitionListCreateAPI.as_view(), name="asset-pr-list-create"),
    path("api/asset-purchase-requisitions/generate-number/", GeneratePRNumberAPI.as_view(), name="asset-pr-generate-number"),
    path("api/asset-purchase-requisitions/<int:pk>/", PurchaseRequisitionDetailAPI.as_view(), name="asset-pr-detail"),

    # Inventory Workflow — GRN
    path("api/inventory/grn/", GRNListCreateAPI.as_view(), name="grn-list-create"),
    path("api/inventory/grn/<int:pk>/", GRNDetailAPI.as_view(), name="grn-detail"),

    # Inventory Workflow — QC
    path("api/inventory/qc/", QCInspectAPI.as_view(), name="qc-inspect"),

    # Inventory Workflow — Stock
    path("api/inventory/stock/", InventoryStockAPI.as_view(), name="inventory-stock"),

    # Inventory Workflow — GI
    path("api/inventory/gi/", GoodsIssueListCreateAPI.as_view(), name="gi-list-create"),

    # fabric_trans
    # fabric_trans

    #fabric_inspection
    #fabric_inspection

    # urls.py
    path('api/inspection/init/<int:qr_id>/', get_inspection_init),
    path('api/qc_insepction/add/', save_inspection),
    path('api/fabric-report/<int:id>/', FabricInsepctionDetailAPI.as_view()),

    #fabric_inspection
    #Defect Category Master
    #Defect Category Master

    path("api/defect-category", DefectCategoryMasAPI.as_view()),
    path("api/defect-category/list", GetDefectCategoryList.as_view()),
    path("api/defect-category/<int:id>/", DefectCategoryMasDetailAPI.as_view()),



    #Defect Category Master
    #Defect Category Master

    #Defect Master
    #Defect Master

    path("api/defect", DefectMasAPI.as_view()),
    path("api/defect/list", GetDefectList.as_view()),
    path("api/defect/<int:id>/", DefectMasDetailAPI.as_view()),



    #Defect Master
    #Defect Master

    #rack Master
    #rack Master

    path("api/rack", RackMasAPI.as_view()),
    path("api/rack/list", GetRackList.as_view()),
    path("api/rack/<int:id>/", RackMasDetailAPI.as_view()),



    #rack Master
    #rack Master


     #fabric_inspection
    #fabric_inspection

    # urls.py
    path('api/cutting_inspection/init/<int:qr_id>/', get_cutting_inspection_init),
    path('api/qc_cutting_inspection/add/', save_cutting_inspection),
    path('api/cutting-report/<int:id>/', CuttingInsepctionDetailAPI.as_view()),

    #fabric_inspection


    ##rack Allocation
    ##rack Allocation


    path('api/rack_allocation/add/', saveRackAllocation.as_view()),

    ##rack Allocation
    ##rack Allocation

    # cutting management
    # cutting management

    path("api/cutting/get_marker/",getMarkerCreation.as_view()),
    path("api/cutting/get_orderdet/",getOrderDetailsAndFirstMarker.as_view()),
    path("api/cutting/get_plydet/",getOrderDetailsAndFirstPly.as_view()),
    path("api/cutting/update_marker/",UpdateMarkerMas.as_view()), 
    path("api/cutting/marker_list/", getCuttingMarkerList.as_view()),    
    path("api/cutting/cut_plan_list/", getCutPlanList.as_view()),
    # path("api/cutting/get_lay_plan/", getLayPlan.as_view()),
    path("api/cutting/priority_plan_list/", getPriorotyNoList.as_view()),
    path("api/cutting/get_po_nos/<int:style_id>/", getPoNosForStyle.as_view()),

    # cutting management
    # cutting management


    # ================= MASTER SECTION APIs =================

    # Model Number Master CRUD
    path("api/model-number-master/", ModelNumberMasterListCreateAPI.as_view(), name="model-number-master-list-create"),
    path("api/model-number-master/<int:pk>/", ModelNumberMasterDetailAPI.as_view(), name="model-number-master-detail"),

    # Location Master CRUD
    path("api/location-master/", LocationMasterListCreateAPI.as_view(), name="location-master-list-create"),
    path("api/location-master/<int:pk>/", LocationMasterDetailAPI.as_view(), name="location-master-detail"),

    # Department Master CRUD
    path("api/department-master/", DepartmentMasterListCreateAPI.as_view(), name="department-master-list-create"),
    path("api/department-master/<int:pk>/", DepartmentMasterDetailAPI.as_view(), name="department-master-detail"),

    # Bulk Upload APIs
    path("api/model-number-master/bulk-upload/", ModelNumberBulkUploadAPI.as_view(), name="model-number-bulk-upload"),
    path("api/location-master/bulk-upload/", LocationBulkUploadAPI.as_view(), name="location-bulk-upload"),

    # AMC Contract Master CRUD
    path("api/amc-contract/", AMCContractListCreateAPI.as_view(), name="amc-contract-list-create"),
    path("api/amc-contract/<int:pk>/", AMCContractDetailAPI.as_view(), name="amc-contract-detail"),

    # AMC Machine Mapping
    path("api/amc-mapping/", AMCMachineMappingListCreateAPI.as_view(), name="amc-mapping-list-create"),
    path("api/amc-mapping/<int:pk>/", AMCMachineMappingDetailAPI.as_view(), name="amc-mapping-detail"),
    path("api/amc-lookup/", AMCLookupBySerialAPI.as_view(), name="amc-lookup-serial"),

    # Depreciation Master CRUD
    path("api/depreciation-master/", DepreciationMasterListCreateAPI.as_view(), name="depreciation-master-list-create"),
    path("api/depreciation-master/<int:pk>/", DepreciationMasterDetailAPI.as_view(), name="depreciation-master-detail"),

    # Category Master CRUD
    path("api/category-master/", CategoryMasterListCreateAPI.as_view(), name="category-master-list-create"),
    path("api/category-master/<int:pk>/", CategoryMasterDetailAPI.as_view(), name="category-master-detail"),

    # Activity Logs
    path("api/activity-logs/", ActivityLogListAPI.as_view(), name="activity-log-list"),

    # Admin Panel URL 
    path("api/admin/client-user-list/", ClientUserListAPI.as_view()),
    path("api/admin/user-detail/<int:pk>/", AdminUserDetailAPI.as_view(), name="admin-user-detail"),
    path("api/admin/user-bulk-delete/", AdminUserBulkDeleteAPI.as_view()),

    # ── Maintenance Module ────────────────────────────────────────────────────
    # Work Orders (Maintenance Requests)
    path("api/work-orders/",                              MaintenanceRequestListCreateAPI.as_view(), name="work-order-list-create"),
    path("api/work-orders/<int:pk>/",                     MaintenanceRequestDetailAPI.as_view(),     name="work-order-detail"),
    path("api/work-orders/<int:pk>/assign/",              MaintenanceRequestAssignAPI.as_view(),     name="work-order-assign"),
    path("api/work-orders/<int:pk>/status/",              MaintenanceRequestStatusAPI.as_view(),     name="work-order-status"),
    path("api/work-orders/<int:pk>/logs/",                MaintenanceRequestLogsAPI.as_view(),       name="work-order-logs"),
    path("api/work-orders/<int:pk>/close/",               MaintenanceRequestCloseAPI.as_view(),      name="work-order-close"),
    path("api/work-orders/<int:pk>/parts/",               MaintenancePartsUsageAPI.as_view(),        name="work-order-parts"),
    path("api/work-orders/<int:pk>/attachments/",         MaintenanceAttachmentAPI.as_view(),        name="work-order-attachments"),
    # Technicians & Spare Parts
    path("api/technicians/",                              TechnicianListAPI.as_view(),               name="technician-list"),
    path("api/spare-parts/",                              SparePartListAPI.as_view(),                name="spare-part-list"),
    # Asset Maintenance History
    path("api/assets/<int:asset_id>/maintenance-history/", MaintenanceHistoryAPI.as_view(),          name="maintenance-history"),

    # ── Maintenance Scheduler ────────────────────────────────────────────────
    # Schedule CRUD
    path("api/schedules/",                          MaintenanceScheduleListCreateAPI.as_view(), name="schedule-list-create"),
    path("api/schedules/alerts/",                   ScheduleAlertAPI.as_view(),                 name="schedule-alerts"),
    path("api/schedules/run-now/",                  RunSchedulerNowAPI.as_view(),               name="schedule-run-now"),
    path("api/schedules/<int:pk>/",                 MaintenanceScheduleDetailAPI.as_view(),     name="schedule-detail"),
    path("api/schedules/<int:pk>/logs/",            ScheduleLogsAPI.as_view(),                  name="schedule-logs"),
    # All schedule execution logs (cross-schedule)
    path("api/schedule-logs/",                      AllScheduleLogsAPI.as_view(),               name="all-schedule-logs"),
]
