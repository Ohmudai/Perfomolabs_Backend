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
from django.conf.urls.static import static
from django.conf import settings

from apps.client_user.api.fabric.line_issue import CuttingIssueLineListAPI, SaveCuttingIssueLineAPI
from apps.client_user.api.planner.reports import GetMMWiseDelayStatusDataAPI, GetOrderProgressTandAData, GetTandASummaryData,GetMMWiseDelayTandAData,GetOrderProgressData,SaveOrderProgressMom,GetOrderProgressMom,GetOrderProgressMomAll,GetOrderProgressMomMMWiseDelay
from apps.client_user.api.planner.template_mas import PlTemplateActivityCloneAPI, PlTemplateActivityGetAPI, PlTemplateActivitySaveAPI, PlTemplateMasAPI, PlTemplateMasDetailAPI, PlTemplateMasListAPI, PlTemplateSBAPI, PlTemplateSBForPlanAPI
from apps.client_user.api.planner.template_mas import PlTemplateMasAPI
from core.api.admin_auth_api import AdminLoginAPI, AdminRefreshTokenAPI
from core.api.export_status_api import export_status
from core.api.terms_conditions_admin_api import TermsAndConditionAPI
from core.api.terms_and_conditions_user_api import TermsAndConditionAPIUser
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
from core.api.tenant_module_mapper_api import TenantModuleMapperAPI
from core.api.module_api import ModuleAPI
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI,TenantListCreateAPI, TenantDetailAPI 

from apps.client_user.api.fabric.qc_insepction import get_inspection_init,save_inspection,FabricInsepctionDetailAPI

from apps.client_user.api.fabric.lay_entry import getLotPlanNoSB,getLotPlanLayNoSB,get_lot_plan_details,LayEntryUpdateAPI,LayEntrySaveAPI,LayEntryEditGetAPI,LayEntryListAPI

from apps.client_user.api.fabric.bundle_qc_insepction import get_cutting_inspection_init,save_cutting_inspection,CuttingInsepctionDetailAPI

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList,DefectCategoryMasAPI,GetDefectCategoryList,DefectCategoryMasDetailAPI,DefectMasAPI,GetDefectList,DefectMasDetailAPI,EmbellishmentMasAPI,GetEmbellishmentList,EmbellishmentMasDetailAPI,RackMasAPI,GetRackList,RackMasDetailAPI,getDefectCategorySB
from apps.client_user.api.fabric.capacity_entry import CapacityEntryListAPI, CapacityEntryCreateAPI, CapacityEntryDetailAPI, CapacityEntryUpdateAPI, getCapacityEntrySB,CapacityEntryByCompanyMonthAPI
from apps.voice_assistant.views import VoiceExecuteAPI
# from apps.client_user.api.common.masters import company_list_create, company_detail
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI, ColorListCreateAPI, ColorDetailAPI, FabricTypeListCreateAPI, FabricTypeDetailAPI, FinishFabricListCreateAPI, FinishFabricDetailAPI, GrayFabricTypeListCreateAPI, GrayFabricTypeDetailAPI, BuyerListCreateAPI, BuyerDetailAPI, SizeListCreateAPI, SizeDetailAPI, SizeGroupListCreateAPI, SizeGroupDetailAPI, PartyListCreateAPI, PartyDetailAPI, CurrencyListCreateAPI, CurrencyDetailAPI, HsnListCreateAPI, HsnDetailAPI, UomListCreateAPI, UomDetailAPI, getPartySB, getCompanySB, getMonthSB, getBuyerSB, getFabtypeSB, geColorSB, getMillSB, getFabSB, getUomSB, getProcesssSB,getEmblishSB

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList,GetRackLineDetail,GetRackLineDetails,GetRackLineAllottedDetails
from apps.client_user.api.fabric.fab_grn import getFabGrnListApi

from apps.client_user.api.fabric.fab_issue import get_request_details,SaveFabricIssueAPI,FabricIssueListAPI,FabricIssueEditGetAPI,FabricIssueUpdateAPI
# from apps.client_user.api.fabric.fab_grn import getFabricGrn
from apps.client_user.api.fabric.fab_grn import getGrnDetails, updateGrnDetails,  getGrnRolls, CreateGrn, getGrn

# from apps.client_user.api.fabric.fab_grn import getFabricGrn
from apps.client_user.api.fabric.fab_grn import getGrnDetails, updateGrnDetails,  getGrnRolls,saveRackAllocation,GetRollDetailByQR

from apps.client_user.api.fabric.qc_insepction import save_inspection,FabricInsepctionDetailAPI,get_inspection_init,getRackSB



from apps.client_user.api.fabric.cutting import getMarkerCreation ,UpdateMarkerMas,UpdatePliesForMarker, getCuttingMarkerList, getCutPlanList, getOrderList, getOrderDetailsAndFirstMarker,getPrirityPlan, getPoNosForStyle, getPriorotyNoList, getOrderDetailsAndFirstPly, UpdatePriorityPlan, getFabRequestList, getFabRequest, UpdateFabricRequest, getStlyeSB, getPlanSB,getFabricReqSB, GmtColorSB, getlotPlanData, SaveLotPlan, getLotPlan, getLotPlanList, fabricSB, PartSb, getLayList, getLayEntry, saveBundling, getBundleList, getLayListForRecSm, SaveBundleData, getSuperMarkerketRec,PartSBForLineISsue,getBundleStkDetData

from apps.client_user.api.fabric.fab_issue import getIssueSB
from apps.client_user.api.planner.to_do import GetToDoListAPI
from apps.client_user.api.planner.activity import getTaskMasList , GetPlanCompData, GetActivityInfoAPI
from apps.client_user.api.planner.sample_cost import PlSampleCostEntryAPI,PlSampleCostEntryListAPI,PlSampleCostEntryDetailAPI,PlSampleCostEntryViewAPI
from apps.client_user.api.planner.plan_entry import PlCbrSBForPlanAPI,GetCbrDetAPI,GetTemplateActivityAPI,AddPlanningAPI,GetPlanningAPI,GetClonePlanningDetAPI,GetClonePlanningDetAPI,DeletePlanningAPI, PlCloneCbrSBForPlanAPI,UpdateManualPlanningDatesAPI,UpdateAutoPlanningDatesAPI,ListPlanEntryAPI,GetActivitySrcDateAPI

from apps.maintanance.api.asset_api import (
     AssetListCreateAPI, AssetDetailAPI,
    AssetCategoryListAPI, AssetModelListAPI, VendorListAPI,
    LocationListAPI, DepartmentListAPI, UserListAPI, 
    GenerateAssetTagAPI, GenerateQRCodeAPI, FetchQRCodeAPI,
    AssetDocumentUploadAPI, AssetDocumentDeleteAPI,
    CalculateDepreciationAPI, DepreciationHistoryAPI,
    ValidatePurchaseOrderAPI, AssetBulkUploadAPI, AssetReportAPI,
    AssetTransferAPI, AssetTransferDetailAPI,
    AssetRequisitionAPI, AssetRequisitionDetailAPI,
    AvailableAssetListAPI, AssetAllocationAPI, AssetTransferApprovalAPI,
    AssetRequisitionApprovalAPI, RequisitionCanApproveAPI,
    PurchaseOrderListCreateAPI, PurchaseOrderDetailAPI, GeneratePONumberAPI,
    POApproveAPI,
    GRNListCreateAPI, GRNDetailAPI,
    QCInspectAPI,
    InventoryStockAPI,
    GoodsIssueListCreateAPI,
    PurchaseRequisitionListCreateAPI, PurchaseRequisitionDetailAPI, GeneratePRNumberAPI,
    UserMasterListCreateAPI, UserMasterDetailAPI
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
    ActivityLogListAPI, TechnicianMasterListCreateAPI, TechnicianMasterDetailAPI, GenerateTechnicianIdAPI,
    ChecklistMasterListCreateAPI, ChecklistMasterDetailAPI,
    ActivityTemplateListCreateAPI, ActivityTemplateDetailAPI,
    DefectTypeMasterListCreateAPI, DefectTypeMasterDetailAPI
)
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
    MaintenanceRequestChecklistUpdateAPI,
)

from apps.maintanance.api.scheduler_api import (
    MaintenanceScheduleListCreateAPI,
    MaintenanceScheduleDetailAPI,
    ScheduleLogsAPI,
    AllScheduleLogsAPI,
    RunSchedulerNowAPI,
    ScheduleAlertAPI,
)
from apps.maintanance.api.checklist_api import (
    AssetChecklistDetailsAPI,
    ChecklistExecutionCreateAPI,
    ChecklistExecutionUpdateAPI,
    ChecklistExecutionListAPI,
    ChecklistExecutionDetailAPI,
    ChecklistExecutionStatusAPI,
)

from core.api.client_user_list_api import ClientUserAPI, UserPermissionListAPI, UserPermissionRemoveAPI, UserPermissionAssignAPI
from core.api.effective_permission_api import EffectivePermissionAPI
from core.api.admin_user_detail_api import AdminUserDetailAPI
from core.api.admin_users_api import AdminUserAPI
from core.api.admin_user_detail_api import AdminUserBulkDeleteAPI
from core.api.admin_normal_user_api import AdminNormalUserDetailAPI
from core.api.admin_normal_user_api import AdminBulkUserDeleteAPI
from core.api.tenant_based_unit_api import TenantBasedAPI 
from core.api.tenant_api import TenantAPI
from core.api.company_api import CompanyAPI
from core.api.department_api import DepartmentAPI
from core.api.role_api import RoleAPI
from core.api.bulk_upload_api import BulkUploadAPI
from core.api.permission_api import PermissionAPI
from core.api.role_api import (
    RolePermissionAssignAPI,
    RolePermissionRemoveAPI,
    RolePermissionListAPI
)
from core.api.company_api import CompanyAPI
from core.api.tenant_bulk_upload_api import BulkTenantUploadAPI
from core.api.department_user_bulk_upload_api import UserBulkDepartmentUploadAPI
from core.api.client_tenant_bulk_upload_api import UserBulkTenantUploadAPI
from apps.client_user.api.common.color_bulk_upload import ColorBulkUploadAPI
from apps.client_user.api.common.size_bulk_upload import SizeBulkUploadAPI
from apps.client_user.api.common.company_bulk_upload import CompanyBulkUploadAPI
from apps.client_user.api.common.sizegroup_bulk_upload import SizeGroupBulkUploadAPI
from core.api.terms_popup_check_api import TermsPopupCheckAPIView

from core.api.subscription_plans import SubscriptionPlanAPI
from core.api.company_subscription import CompanySubscriptionAPI
from core.api.user_subscription_plans import UserSubscriptionPlanAPI
from core.api.company_subscription_plan_company_specific import UserCompanySubscriptionPlanAPI
from core.api.subscription_notificationlog_api import NotificationlogAPI
from core.api.maintanance_login_activity_log_api import CombinedActivityLogAPI

from core.api.menu_config import SaveMenuGroup, getMenuGroupList, getMenuGroup, getMenuSubGroup, getMenuSubGroupList, SaveMenuSubGroup, getMenuList , SaveMenu, getMenu , getMenuConfig , saveMenuConfig

from core.api.menu_config import SaveMenuGroup, getMenuGroupList, getMenuGroup, getMenuSubGroup, getMenuSubGroupList, SaveMenuSubGroup, getMenuList , SaveMenu, getMenu , getMenuConfig , saveMenuConfig

from core.api.api_mgmt import getApiList, SaveApi, getApi,getApiParams, getActiveCompanyList,SaveConnectionAuth,getCompanyConnList,DeleteConnection,SaveConnectionAuthDetails,getAuthApiDet,getAuthDet,getApiList,SaveParamConfig,ExecuteAPI,JWTTest,SaveApiDetInfoJson
# api

from apps.client_user.api.fabric.embellish_capacity_entry import (
    GetEmblishMasterListAPI,
    AddEmblishCapacityEntryAPI,
    ListEmblishCapacityEntryAPI,
    GetEmblishCapacityEntryAPI,
    GetEmblishCapacityViewAPI,
    GetEmblishCapacityDetAPI,
    GetEmblishCapacityDataByMonthAPI,
)

from apps.client_user.api.fabric.order_entry import ( GetPOSizesAPI, OrderEntrySaveAPI,OrderEntryListAPI,OrderEntryDetailAPI,OrderEntryDeleteAPI, UnitCapacityDetailAPI, UpdatePOEntryAPI, UpdateUnitAllocationAPI,GetPOEntryAPI
)


from apps.client_user.api.common.planning_masters import ActivityMasAPI, ActivityMasDetailAPI, BuyerDeptMasAPI, BuyerDeptMasDetailAPI, GetActivityList, GetActivitySB,GetKeyActivitySB, GetBuyerDeptList, GetBuyerDeptSB, GetGrayFabricTypeList, GetResponsibilityList, GetResponsibilitySB, GetSizeGroupSB, GetSizeList, GetSizeSB, GetUserSB,GrayFabricTypeMasAPI,GrayFabricTypeMasDetailAPI, ResponsibilityMasAPI, ResponsibilityMasDetailAPI, SizeMasAPI, SizeMasDetailAPI,getGrayFabricTypeSB,FinishFabricMasAPI,FinishFabricMasDetailAPI, GetFinishFabricList,getFinishFabricSB,GetFabricTypeList,FabricTypeMasAPI,FabricTypeMasDetailAPI,getFabricTypeSB,GetCurrencyList,CurrencyMasAPI,CurrencyMasDetailAPI,getCurrencySB,GetOrderStyleNoList,OrderStyleNoMasAPI,OrderStyleNoMasDetailAPI,getOrderStyleNoSB,GetStyleTypeList,StyleTypeMasAPI,StyleTypeMasDetailAPI,getStyleTypeSB,GetSeasonList,SeasonMasAPI,SeasonMasDetailAPI,getSeasonSB,GetCompanyAccountsList,CompanyAccountsMasAPI,CompanyAccountsMasDetailAPI,getCompanyAccountsSB,GetBuyerStyleNoList,BuyerStyleNoMasAPI,BuyerStyleNoMasDetailAPI,getBuyerStyleNoSB,GetMarketingManagerList,MarketingManagerMasAPI,MarketingManagerMasDetailAPI,GetMarketingManagerSB,GetMerchandiserList,MerchantMasAPI,MerchantMasDetailAPI,GetMerchandiserSB,GetTailorList, GetTailorSB,TailorMasAPI, TailorMasDetailAPI
from apps.client_user.api.common.party_bulk_upload import PartyBulkUploadAPI
from apps.client_user.api.common.currency_bulk_upload import CurrencyBulkUploadAPI
from apps.client_user.api.common.hsn_bulk_upload import HsnBulkUploadAPI
from apps.client_user.api.common.uom_bulk_upload import UomBulkUploadAPI
from core.api.client_user_uplod_api import UserBulkUploadAPI

# Karthii-planner
from apps.client_user.api.planner.config import listUsers, getUserConfig, SaveUserConfig, SaveCmpConfig, listCompany, getCmpConfig, getProductConfig, SaveProductConfig
from apps.client_user.api.planner.masters import GetTeamsList, TeamsModelAPI, TeamsDetailAPI,GetTeamsSB, GetUserSBPl, GetIstyleList ,IstyleModelAPI,IstyleSB, IstyleDetailAPI, GetITemplateSB
from apps.client_user.api.planner.template_mas import PlInstantTemplateMasAPI, PlInstantTemplateMasDetailAPI, PlInstantTemplateMasListAPI, PlInstantTemplateActivityGetAPI, PlInstantTemplateActivitySaveAPI
from apps.client_user.api.planner.itask import GetInstantTmpData, SaveInstantTask, getInstantTaskList, getInstantTaskListApp, GetInstantMasData , DeleteItaskData, UpdateApp, GetInstantMasCompData, getActivityInfo, GetTaskInfo, UpdateITask, ListUserInstantTasks, GetQrData
from apps.client_user.api.planner.task import StartTaskViaQr, RejectTaskViaQr, GetUserForRes, GeMainTaskInfo, saveActEntry,UpdateTasksInScheduler,UpdateInstantActivityStatus
from core.api.export_api import CompanyDatabaseExportAPIView

from apps.client_user.api.common.filters import getCbrFilter

# Karthii-planner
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

    path("api/tenant/", TenantListCreateAPI.as_view(), name="tenant-list-create"),
    path("api/tenant/<int:pk>/", TenantDetailAPI.as_view(), name="tenant-detail"),

    # Color Master
    path("api/color/", ColorListCreateAPI.as_view(), name="color-list-create"),
    path("api/color/<int:pk>/", ColorDetailAPI.as_view(), name="color-detail"),

    # Buyer Master
    path("api/buyer/", BuyerListCreateAPI.as_view(), name="buyer-list-create"),
    path("api/buyer/<int:pk>/", BuyerDetailAPI.as_view(), name="buyer-detail"),

    path("api/admin/client-user-list/", ClientUserAPI.as_view()),
    path("api/admin/user-detail/<int:pk>/", AdminUserDetailAPI.as_view(), name="admin-user-detail"),
    path("api/admin/user-bulk-delete/", AdminUserBulkDeleteAPI.as_view()),
    path('api/admin/normal-user/bulk-delete/', AdminBulkUserDeleteAPI.as_view()),
    path("api/admin/normal-user/<int:pk>/", AdminNormalUserDetailAPI.as_view()),

    #bulk upload
    path("api/admin/client-user/bulk-upload/", BulkUploadAPI.as_view()),
    path("api/admin/client-user/bulk-upload/download/<uuid:upload_id>/", BulkUploadAPI.as_view()),

    path("api/user/bulk-upload/", UserBulkUploadAPI.as_view()),
    # fabric masters
    # fabric masters
    
    path("api/fabric-godown", FabricGodownMasAPI.as_view()),
    path("api/fabric-godown/list", GetFabricGodownList.as_view()),
    path("api/fabric-godown/<int:id>/", FabricGodownMasDetailAPI.as_view()),

    # Capacity Entry
    path('api/capacity-entry/list/',                         CapacityEntryListAPI.as_view()), 
    # Detail (edit-load)
    path('api/capacity-entry/<int:pk>/',                     CapacityEntryDetailAPI.as_view()), 
    # Create
    path('api/capacity-entry/create/',                       CapacityEntryCreateAPI.as_view()), 
    # Update
    path('api/capacity-entry/update/<int:pk>/',              CapacityEntryUpdateAPI.as_view()), 
    # Dropdown / searchbar
    path('api/capacity-entry/sb/',                           getCapacityEntrySB.as_view()),
    path('api/capacity-entry/sb/<int:cmp_id>/',              getCapacityEntrySB.as_view()),
    path('api/capacity-entry/sb/<int:cmp_id>/<str:entry_id>/', getCapacityEntrySB.as_view()),
    path('api/capacity-entry/by-cmp-month/', CapacityEntryByCompanyMonthAPI.as_view()),

    # fabric masters
    # fabric masters


    # common masters
    # common masters


    # Size Master
    # path("api/size/", SizeListCreateAPI.as_view(), name="size-list-create"),
    # path("api/size/<int:pk>/", SizeDetailAPI.as_view(), name="size-detail"),

    # Size Group Master
    path("api/size-group/", SizeGroupListCreateAPI.as_view(), name="size-group-list-create"),
    path("api/size-group/<int:pk>/", SizeGroupDetailAPI.as_view(), name="size-group-detail"),

    # Party Master
    path("api/party/", PartyListCreateAPI.as_view(), name="party-list-create"),
    path("api/party/<int:pk>/", PartyDetailAPI.as_view(), name="party-detail"),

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
    path("api/fab_grn/get_grn/<int:grn_id>/", getGrn.as_view()),
    path("api/fab_grn/create_grn/", CreateGrn.as_view()),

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

    # User Master CRUD
    path("api/user-master/", UserMasterListCreateAPI.as_view(), name="user-master-list-create"),
    path("api/user-master/<int:pk>/", UserMasterDetailAPI.as_view(), name="user-master-detail"),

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

    # Requisition can-approve check (used by frontend to determine button visibility)
    path("api/requisitions/can-approve/", RequisitionCanApproveAPI.as_view(), name="asset-requisition-can-approve"),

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

    path('api/inspection/init/<int:qr_id>/', get_inspection_init),
    path("api/qc_insepction/add/", save_inspection),
    path('api/fabric-report/<int:id>/', FabricInsepctionDetailAPI.as_view()),

    #fabric_inspection
    #Defect Category Master
    #Defect Category Master

    path("api/defect-category", DefectCategoryMasAPI.as_view()),
    path("api/defect-category/list", GetDefectCategoryList.as_view()),
    path("api/defect-category/<int:id>/", DefectCategoryMasDetailAPI.as_view()),
    path("api/masters/defect_category_sb/", getDefectCategorySB.as_view()),

    #terms and conditions admin panel api
    path("api/admin/terms-and-conditions/", TermsAndConditionAPI.as_view(), name="terms-and-conditions"),
    path("api/admin/terms-and-conditions/<int:id>/", TermsAndConditionAPI.as_view(), name="terms-and-conditions-detail"),


    path("api/user-terms-acceptance/", TermsPopupCheckAPIView.as_view(), name="terms-popup-check"),

    #terms and conditions Mes-ts api
    path("api/user/terms-and-conditions/", TermsAndConditionAPIUser.as_view(), name="terms-and-conditions-users"),
      path("api/user/terms-and-conditions/<int:id>/", TermsAndConditionAPIUser.as_view(), name="terms-and-conditions-user-detail"),
    #Defect Category Master
    #Defect Category Master

    #Defect Master
    #Defect Master

    path("api/defect", DefectMasAPI.as_view()),
    path("api/defect/list", GetDefectList.as_view()),
    path("api/defect/<int:id>/", DefectMasDetailAPI.as_view()),
    path("api/embellishment", EmbellishmentMasAPI.as_view()),
    path("api/embellishment/list", GetEmbellishmentList.as_view()),
    path("api/embellishment/<int:id>/", EmbellishmentMasDetailAPI.as_view()),
    path("api/masters/defect_category_sb/", getDefectCategorySB.as_view()),
    path("api/masters/RackSB/", getRackSB.as_view()),


    #Defect Master
    #Defect Master

    #rack Master
    #rack Master

    path("api/rack", RackMasAPI.as_view()),
    path("api/rack/list", GetRackList.as_view()),
    path("api/rack/<int:id>/", RackMasDetailAPI.as_view()),
    path("api/get_rack_columns/<int:rack_id>/", GetRackLineDetails.as_view()),
    path("api/get_rack_details/", GetRackLineAllottedDetails.as_view()),
    path('api/get_rack_line_detail/<int:pk>/', GetRackLineDetail.as_view()),
    path('api/get_roll_detail_by_qr/<int:pk>/', GetRollDetailByQR.as_view()),



    #rack Master
    #rack Master


    # cutting management
    # cutting management

    path("api/cutting/get_marker/",getMarkerCreation.as_view()),
    path("api/cutting/get_orderdet/",getOrderDetailsAndFirstMarker.as_view()),
    path("api/cutting/get_plan/",getPrirityPlan.as_view()),
    path("api/cutting/get_plydet/",getOrderDetailsAndFirstPly.as_view()),
    path("api/cutting/update_marker/",UpdateMarkerMas.as_view()), 
    path("api/cutting/update_plies/",UpdatePliesForMarker.as_view()), 
    path("api/cutting/marker_list/", getCuttingMarkerList.as_view()),    
    path("api/cutting/cut_plan_list/", getCutPlanList.as_view()),
    path("api/cutting/order_list/", getOrderList.as_view()),
    # path("api/cutting/get_lay_plan/", getLayPlan.as_view()),
    path("api/cutting/priority_plan_list/", getPriorotyNoList.as_view()),
    path("api/cutting/update_priority/", UpdatePriorityPlan.as_view()),
    path("api/cutting/get_po_nos/<int:style_id>/", getPoNosForStyle.as_view()),
    path("api/cutting/fab_request/", getFabRequestList.as_view()),

    path("api/cutting/get_fab_request/<int:req_id>/", getFabRequest.as_view()),
    path("api/cutting/update_fab_req/", UpdateFabricRequest.as_view()),

    path("api/cutting/lot_plan/", getlotPlanData.as_view()),
    path("api/cutting/save_lot_plan/",SaveLotPlan.as_view()), 
    path("api/cutting/list_lot_plan/",getLotPlanList.as_view()), 
    path("api/cutting/get_lot_plan/<int:pk>/",getLotPlan.as_view()), 

    # bundling & numbering
    # bundling & numbering
    
    path("api/cutting/list_lay/",getLayList.as_view()), 
    path("api/cutting/list_lay_sm/",getLayListForRecSm.as_view()), 
    path("api/cutting/save_bundlling/",saveBundling.as_view()), 
    path("api/cutting/get_lay_entry/<int:pk>/",getLayEntry.as_view()),     
    path("api/get_bundles/<int:lay_id>/", getBundleList.as_view()),


    path("api/cutting/mark_bundle/<int:barcode_id>/", SaveBundleData.as_view()),    
    path("api/cutting/get_re_sm/<int:pk>/",getSuperMarkerketRec.as_view()), 
    # bundling & numbering
    # bundling & numbering
    
    # select box
    # select box

    path("api/cutting/style_sb/", getStlyeSB.as_view()),
    path("api/cutting/mill_sb/", getMillSB.as_view()),
    path("api/cutting/process_sb/", getProcesssSB.as_view()),
    path("api/cutting/party_sb/", getPartySB.as_view()),
    path("api/cutting/company_sb/", getCompanySB.as_view()),
    path("api/cutting/month_sb/", getMonthSB.as_view()),
    path("api/cutting/buyer_sb/", getBuyerSB.as_view()),
    path("api/cutting/uom_sb/", getUomSB.as_view()),
    path("api/cutting/fab_type_sb/", getFabtypeSB.as_view()),
    path("api/cutting/fab_sb/", getFabSB.as_view()),
    path("api/cutting/color_sb/", geColorSB.as_view()),
    path("api/cutting/plan_sb/<int:style_id>/", getPlanSB.as_view()),
    path("api/cutting/fab_req_sb/<int:style_id>/", getFabricReqSB.as_view()),
    path("api/cutting/gmt_color_sb/<int:plan_id>/", GmtColorSB.as_view()),
    path("api/cutting/fabricSB/<int:plan_id>/<int:gmt_color_id>/", fabricSB.as_view()),
    
    path("api/cutting/partsb/<int:plan_id>/<int:gmt_color_id>/<int:fabric_id>/", PartSb.as_view()),
    path("api/cutting/issue_sb/<int:style_id>/<int:gmt_color_id>/<int:fabric_id>/<int:part_id>/<int:plan_id>/<int:issue_id>/", getIssueSB.as_view()),


    # select box
    # select box

    # cutting management
    # cutting management

    ##Fabirc Issue
    ##Fabirc Issue

    path("api/fab_issue/get-request-details/<int:req_id>/", get_request_details.as_view()),
    path('api/fab_issue/save/', SaveFabricIssueAPI.as_view()),
    path('api/fab_issue/list/',              FabricIssueListAPI.as_view()),
    path('api/fab_issue/edit/<int:issue_id>/',   FabricIssueEditGetAPI.as_view()),
    path('api/fab_issue/update/<int:issue_id>/', FabricIssueUpdateAPI.as_view()),

    ##Fabirc Issue
    ##Fabirc Issue
    ##Fabirc Issue

    ##Lay Entry
    ##Lay Entry

    path("api/lay_entry/lot_plan_sb/<int:style_id>/", getLotPlanNoSB.as_view()),
    path("api/lay_entry/lot_plan_lay_sb/<int:lot_plan_mas_id>/", getLotPlanLayNoSB.as_view()),
    path("api/lay_entry/get-lot_plan-details/<int:lot_plan_layer_id>/", get_lot_plan_details.as_view()),
    path('api/lay_entry/save/', LayEntrySaveAPI.as_view()),
    path('api/lay_entry/list/',              LayEntryListAPI.as_view()),
    path('api/lay_entry/edit/<int:lay_id>/',   LayEntryEditGetAPI.as_view()),
    path('api/lay_entry/update/<int:lay_id>/', LayEntryUpdateAPI.as_view()),

    ##Lay Entry
    ##Lay Entry
    ##Lay Entry

    ## Lay Entry
    ## Lay Entry

    # path('api/lay_entry/save/', SaveLayEntry.as_view()),

    ## Lay Entry
    ## Lay Entry
    ## Lay Entry


    # MASTER SECTION APIs 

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

    # Checklist Master CRUD
    path("api/checklist-master/", ChecklistMasterListCreateAPI.as_view(), name="checklist-master-list-create"),
    path("api/checklist-master/<int:pk>/", ChecklistMasterDetailAPI.as_view(), name="checklist-master-detail"),

    # Activity Template CRUD
    path("api/activity-template/", ActivityTemplateListCreateAPI.as_view(), name="activity-template-list-create"),
    path("api/activity-template/<int:pk>/", ActivityTemplateDetailAPI.as_view(), name="activity-template-detail"),

    # Technician Master CRUD
    path("api/technician-master/", TechnicianMasterListCreateAPI.as_view(), name="technician-master-list-create"),
    path("api/technician-master/generate-id/", GenerateTechnicianIdAPI.as_view(), name="technician-master-generate-id"),
    path("api/technician-master/<int:pk>/", TechnicianMasterDetailAPI.as_view(), name="technician-master-detail"),

    # Defect Type Master CRUD
    path("api/defect-type-master/", DefectTypeMasterListCreateAPI.as_view(), name="defect-type-master-list-create"),
    path("api/defect-type-master/<int:pk>/", DefectTypeMasterDetailAPI.as_view(), name="defect-type-master-detail"),

    # Activity Logs
    path("api/activity-logs/", ActivityLogListAPI.as_view(), name="activity-log-list"),

    # Admin Panel URL 
    path("api/admin/client-user/<int:user_id>/", ClientUserAPI.as_view(), name="client-user-detail"),
    path("api/admin/client-user/", ClientUserAPI.as_view(), name="add-client-user"),

    path("api/admin/tenants/", TenantAPI.as_view()),
    path("api/admin/tenants/<int:tenant_id>/", TenantAPI.as_view()),

    path("api/user/tenants/", TenantBasedAPI.as_view()),
    path("api/user/tenants/<int:tenant_id>/", TenantBasedAPI.as_view()),

    path('api/admin/companies/bulk-delete/', CompanyAPI.as_view()),
    path("api/admin/companies/", CompanyAPI.as_view()),
    path("api/admin/companies/<int:company_id>/", CompanyAPI.as_view()),
    

    path("api/admin/departments/", DepartmentAPI.as_view()),
    path("api/admin/departments/<int:department_id>/", DepartmentAPI.as_view()),

    path("api/admin/roles/", RoleAPI.as_view()),
    path("api/admin/roles/<int:role_id>/", RoleAPI.as_view()),

    # urls.py
    path('api/cutting_inspection/init/<int:qr_id>/', get_cutting_inspection_init),
    path('api/qc_cutting_inspection/add/', save_cutting_inspection),
    path('api/cutting-report/<int:id>/', CuttingInsepctionDetailAPI.as_view()),

    #fabric_inspection


    ##rack Allocation
    ##rack Allocation


    path('api/rack_allocation/add/', saveRackAllocation.as_view()),
    #permission
    path("api/admin/permissions/", PermissionAPI.as_view()),
    path("api/admin/permissions/<int:permission_id>/", PermissionAPI.as_view()),

    path("api/admin/role/<int:role_id>/assign-permissions/", RolePermissionAssignAPI.as_view()),
    path("api/admin/role/<int:role_id>/remove-permissions/", RolePermissionRemoveAPI.as_view()),
    path("api/admin/role/<int:role_id>/permissions/", RolePermissionListAPI.as_view()),

    path("api/admin/user/<int:user_id>/assign-permissions/", UserPermissionAssignAPI.as_view()),
    path("api/admin/user/<int:user_id>/remove-permissions/", UserPermissionRemoveAPI.as_view()),
    path("api/admin/user/<int:user_id>/permissions/", UserPermissionListAPI.as_view()),
    path("api/admin/user/<int:user_id>/effective-permissions/", EffectivePermissionAPI.as_view()),
     path("api/user-department-bulk-upload/", UserBulkDepartmentUploadAPI.as_view()),
    # Bulk Tenant Upload
    path("api/tenant-bulk-upload/", BulkTenantUploadAPI.as_view()),
    path("api/tenant-bulk-upload/<uuid:upload_id>/", BulkTenantUploadAPI.as_view()),
    path("api/user-tenant-bulk-upload/", UserBulkTenantUploadAPI.as_view()),
    #Tenant Module Mapping
    path( "api/tenants/modules/", TenantModuleMapperAPI.as_view(), name="tenant-modules-list" ), 
    path( "api/tenants/<int:tenant_id>/modules/", TenantModuleMapperAPI.as_view(), name="tenant-modules" ),
    path( "api/tenants/<int:tenant_id>/modules/<int:mapping_id>/", TenantModuleMapperAPI.as_view(), name="tenant-module-detail" ),

    path("api/modules/", ModuleAPI.as_view(), name="modules-list"),
    path("api/modules/<int:module_id>/", ModuleAPI.as_view(), name="module-detail"),


    # Bulk Upload Masters
    path("api/color/bulk-upload/", ColorBulkUploadAPI.as_view()),
    path("api/size/bulk-upload/", SizeBulkUploadAPI.as_view()),
    path("api/company/bulk-upload/", CompanyBulkUploadAPI.as_view()),
    path("api/sizegroup/bulk-upload/", SizeGroupBulkUploadAPI.as_view()),


    #Admin user Apis
    path("api/admin/user/<int:id>/", AdminUserAPI.as_view(), name="admin-user"),
      path("api/admin/user/", AdminUserAPI.as_view(), name="admin-user"),


    # menu config
    # menu config


    path("api/admin/save_menugroup/", SaveMenuGroup.as_view()),
    path("api/admin/menu_gp_list/", getMenuGroupList.as_view()),
    path("api/admin/menu_gp_get/<int:pk>/", getMenuGroup.as_view()),

    path("api/admin/menu_sub_gp_list/", getMenuSubGroupList.as_view()),
    path("api/admin/menu_sgp_get/<int:pk>/", getMenuSubGroup.as_view()),
    path("api/admin/save_menusub_group/", SaveMenuSubGroup.as_view()),

    
    path("api/admin/menu_list/", getMenuList.as_view()),
    path("api/admin/save_menu/", SaveMenu.as_view()),
    path("api/admin/get_menu/<int:pk>/", getMenu.as_view()),

    path("api/admin/get_menu_config/<int:role_id>/", getMenuConfig.as_view()),    
    path("api/admin/save_menu_config/",saveMenuConfig.as_view()), 
    # menu config
    # menu config


    #api management
    #api management
    path("api/admin/getActiveCompanyList/", getActiveCompanyList.as_view()),
    path("api/admin/SaveConnectionAuth/", SaveConnectionAuth.as_view()),
    path("api/admin/getCompanyConnList/", getCompanyConnList.as_view()),
    path("api/admin/DeleteConnection/<int:pk>/", DeleteConnection.as_view()),
    path("api/admin/SaveConnectionAuthDetails/", SaveConnectionAuthDetails.as_view()),
    path("api/admin/SaveApiDetInfoJson/", SaveApiDetInfoJson.as_view()),
    path("api/admin/getAuthApiDet/", getAuthApiDet.as_view()),
    path("api/admin/getAuthDet/<int:pk>/", getAuthDet.as_view()),

    path("api/admin/SaveParamConfig/", SaveParamConfig.as_view()),
    path("api/admin/ExecuteAPI/<int:api_id>/",ExecuteAPI.as_view()),
    path("api/admin/JWTTest",JWTTest.as_view()),
    
    path("api/admin/get_api_list/", getApiList.as_view()),
    path("api/admin/save_api/", SaveApi.as_view()),
    path("api/admin/get_api/<int:pk>/", getApi.as_view()),
    path("api/admin/get_api_params/<int:api_id>/", getApiParams.as_view()),
    path("api/admin/get_api_params/<int:api_id>/", getApiParams.as_view()),

    
    #api management
    #api management


    ##embellishment entry
    ##embellishment entry


   path('api/emblish-master-list/',GetEmblishMasterListAPI.as_view(),        name='emblish_master_list'),
 
    # 2. Create / update capacity entry + detail lines
    path('api/emblish-capacity/save/',AddEmblishCapacityEntryAPI.as_view(),     name='emblish_capacity_save'),
 
    # 3. Paginated list of capacity entries
    path('api/emblish-capacity/list/',ListEmblishCapacityEntryAPI.as_view(),    name='emblish_capacity_list'),
 
    # 4. Single entry for edit (left-join master so all rows shown)
    path('api/emblish-capacity/<int:pk>/',GetEmblishCapacityEntryAPI.as_view(),     name='emblish_capacity_detail'),
 
    # 5. Single entry for view-only (only saved detail rows)
    path('api/emblish-capacity/<int:pk>/view/',GetEmblishCapacityViewAPI.as_view(),      name='emblish_capacity_view'),
 
    # 6. Planned qty + pre-allotted qty for given IDs & month
    path('api/emblish-capacity/det/',GetEmblishCapacityDetAPI.as_view(),       name='emblish_capacity_det'),
 
    # 7. Full entry (header + details) by month
    path('api/emblish-capacity/month/<str:month>/', GetEmblishCapacityDataByMonthAPI.as_view(), name='emblish_capacity_by_month'),



    ##embellishment entry
    ##embellishment entry

    ## planning Masters
    ## planning Masters    
    ## planning Masters

    #Gray Fabric Master
    #Gray Fabric Master

    path("api/gray_fabric", GrayFabricTypeMasAPI.as_view()),
    path("api/gray_fabric/list", GetGrayFabricTypeList.as_view()),
    path("api/gray_fabric/<int:id>/", GrayFabricTypeMasDetailAPI.as_view()),
    path("api/masters/gray_fabric_sb/", getGrayFabricTypeSB.as_view()),
    path("api/masters/emblish_sb/", getEmblishSB.as_view()),


    #Gray Fabric Master
    #Gray Fabric Master

    #Gray Fabric Master
    #Gray Fabric Master

    path("api/finish_fabric", FinishFabricMasAPI.as_view()),
    path("api/finish_fabric/list", GetFinishFabricList.as_view()),
    path("api/finish_fabric/<int:id>/", FinishFabricMasDetailAPI.as_view()),
    path("api/masters/finish_fabric_sb/", getFinishFabricSB.as_view()),

    #Fabric Type Master
    #Fabric Type Master

    path("api/fabric_type", FabricTypeMasAPI.as_view()),
    path("api/fabric_type/list", GetFabricTypeList.as_view()),
    path("api/fabric_type/<int:id>/", FabricTypeMasDetailAPI.as_view()),
    path("api/masters/fabric_type_sb/", getFabricTypeSB.as_view()),

    #Currency Master
    #Currency Master

    path("api/currency", CurrencyMasAPI.as_view()),
    path("api/currency/list", GetCurrencyList.as_view()),
    path("api/currency/<int:id>/", CurrencyMasDetailAPI.as_view()),
    path("api/masters/currency_sb/", getCurrencySB.as_view()),

    #Order Style No Master
    #Order Style No Master

    path("api/order_style_no", OrderStyleNoMasAPI.as_view()),
    path("api/order_style_no/list", GetOrderStyleNoList.as_view()),
    path("api/order_style_no/<int:id>/", OrderStyleNoMasDetailAPI.as_view()),
    path("api/masters/order_style_no_sb/", getOrderStyleNoSB.as_view()),

    #Style Type Master
    #Style Type Master

    path("api/style_type", StyleTypeMasAPI.as_view()),
    path("api/style_type/list", GetStyleTypeList.as_view()),
    path("api/style_type/<int:id>/", StyleTypeMasDetailAPI.as_view()),
    path("api/masters/style_type_sb/", getStyleTypeSB.as_view()),

    #Season Master
    #Season Master

    path("api/season", SeasonMasAPI.as_view()),
    path("api/season/list", GetSeasonList.as_view()),
    path("api/season/<int:id>/", SeasonMasDetailAPI.as_view()),
    path("api/masters/season_sb/", getSeasonSB.as_view()),

    #Company Accounts Master
    #Company Accounts Master

    path("api/company_accounts", CompanyAccountsMasAPI.as_view()),
    path("api/company_accounts/list", GetCompanyAccountsList.as_view()),
    path("api/company_accounts/<int:id>/", CompanyAccountsMasDetailAPI.as_view()),
    path("api/masters/company_accounts_sb/", getCompanyAccountsSB.as_view()),

    #Buyer Style No Master
    #Buyer Style No Master

    path("api/buyer_style_no", BuyerStyleNoMasAPI.as_view()),
    path("api/buyer_style_no/list", GetBuyerStyleNoList.as_view()),
    path("api/buyer_style_no/<int:id>/", BuyerStyleNoMasDetailAPI.as_view()),
    path("api/masters/buyer_style_no_sb/", getBuyerStyleNoSB.as_view()),

    #Buyer Style No Master
    #Buyer Style No Master


    #Gray Fabric Master
    #Gray Fabric Master



    #Marketing Manager Master
    #Marketing Manager Master

    path("api/marketing_manager", MarketingManagerMasAPI.as_view()),
    path("api/marketing_manager/list", GetMarketingManagerList.as_view()),
    path("api/marketing_manager/<int:id>/", MarketingManagerMasDetailAPI.as_view()),
    path("api/masters/marketing_manager_sb/", GetMarketingManagerSB.as_view()),

    #Marketing Manager Master
    #Marketing Manager Master

    #Merchandiser Master
    #Merchandiser Master

    path("api/merchandiser", MerchantMasAPI.as_view()),
    path("api/merchandiser/list", GetMerchandiserList.as_view()),
    path("api/merchandiser/<int:id>/", MerchantMasDetailAPI.as_view()),
    path("api/masters/merchandiser_sb/", GetMerchandiserSB.as_view()),

    #Merchandiser Master
    #Merchandiser Master


    # FIlters sb
    # FIlters sb

    path("api/cbr_sb/", getCbrFilter.as_view()),
    

    # FIlters sb
    # FIlters sb


    ## User SB
    ## User SB
    ## User SB
    ## User SB

    path("api/masters/user_sb/", GetUserSB.as_view()),

    ## User SB
    ## User SB

    ##Order Entry
    ##Order Entry
    
    path('api/order_entry/save/',         OrderEntrySaveAPI.as_view(),   name='order_entry_save'),
    path('api/order_entry/list/',         OrderEntryListAPI.as_view(),   name='order_entry_list'),
    path('api/order_entry/<int:pk>/',     OrderEntryDetailAPI.as_view(), name='order_entry_detail'),
    path('api/order_entry/delete/<int:pk>/', OrderEntryDeleteAPI.as_view(), name='order_entry_delete'),
    # Unit capacity check (GET)
    path('api/order-entry/<int:pk>/unit-capacity/<int:cmp_id>/', UnitCapacityDetailAPI.as_view(), name='order-entry-unit-capacity'),
 
    # Update actions (POST)
    path('api/order-entry/update-unit-allocation/', UpdateUnitAllocationAPI.as_view(),      name='order-entry-unit-allocation'),


    ##Order Entry
    ##Order Entry
    ##Order Entry

    ## planning Masters
    ## planning Masters
    path('api/party/bulk-upload/', PartyBulkUploadAPI.as_view()),
    path('api/currency/bulk-upload/', CurrencyBulkUploadAPI.as_view()),
    path("api/hsn/bulk-upload/", HsnBulkUploadAPI.as_view()),
    path('api/uom/bulk-upload/', UomBulkUploadAPI.as_view()),


    ## Issue TO Line
    ## Issue TO Line
    ## Issue TO Line

   path("api/cutting/partSBforlineissue/<int:style_id>/<int:gmt_color_id>/", PartSBForLineISsue.as_view()),
   path("api/cutting/bundle_stk_det/", getBundleStkDetData.as_view()),      
    path('api/line_issue/save/', SaveCuttingIssueLineAPI.as_view()),
    path('api/line_issue/list/',CuttingIssueLineListAPI.as_view()),

    ## Issue TO Line
    ## Issue TO Line

    ##Po entry
    ##Po entry

    path('api/po-entry/update/',                        UpdatePOEntryAPI.as_view(),  name='update_po_entry'),
    path('api/po-entry/get/<int:cbr_id>/',              GetPOEntryAPI.as_view(),     name='get_po_entry'),
    path('api/po-entry/sizes/<int:size_group_id>/',     GetPOSizesAPI.as_view(),     name='get_po_sizes'),
    ##Po entry
    ##Po entry
    ##Po entry


    ## Buyer Department Master
    ## Buyer Department Master  


    path('api/buyer_dept/list',        GetBuyerDeptList.as_view()),
    path('api/buyer_dept',        BuyerDeptMasAPI.as_view()),
    path('api/buyer_dept/<int:id>/',    BuyerDeptMasDetailAPI.as_view()),
    path('api/buyer_dept_sb/',          GetBuyerDeptSB.as_view()),

    ## Buyer Department Master
    ## Buyer Department Master

    ## Size Master
    ## Size Master

    path('api/size/list',        GetSizeList.as_view()),
    path('api/size',        SizeMasAPI.as_view()),
    path('api/size/<int:id>/',    SizeMasDetailAPI.as_view()),
    path('api/size_sb/',          GetSizeSB.as_view()),

    ## Size Master
    ## Size Master
    ## Size Master


    ## Tailor Mas
    ## Tailor Mas
    ## Tailor Mas
    
    path('api/tailor/list',        GetTailorList.as_view()),
    path('api/tailor',        TailorMasAPI.as_view()),
    path('api/tailor/<int:id>/',    TailorMasDetailAPI.as_view()),
    path('api/tailor_sb/',          GetTailorSB.as_view()),

    ## Tailor Mas
    ## Tailor Mas

    ##Responsibility Master
    ##Responsibility Master


    path('api/responsibility/list/',        GetResponsibilityList.as_view()),
    path('api/responsibility',         ResponsibilityMasAPI.as_view()),
    path('api/responsibility/<id>/', ResponsibilityMasDetailAPI.as_view()),
    path('api/responsibility_sb/',          GetResponsibilitySB.as_view()),

    ##Responsibility Master

    ##Subscription plans admin panel API
    path("api/admin/subscription-plans/", SubscriptionPlanAPI.as_view(), name="subscription-plan-list"),
    path("api/admin/subscription-plans/<int:id>/", SubscriptionPlanAPI.as_view(), name="subscription-plan-detail"),

##Subscription plans user  API
    path("api/user/subscription-plans/", UserSubscriptionPlanAPI.as_view(), name="user-subscription-plan-list"),
    path("api/user/subscription-plans/<int:id>/", UserSubscriptionPlanAPI.as_view(), name="user-subscription-plan-detail"),
    path("api/user/company-specific-subscription-plans/<int:company_id>/", UserCompanySubscriptionPlanAPI.as_view(), name="user-subscription-plan-detail-sompany-specific"),


    #notification log api for admin panel
      path("api/admin/subscription-notificationlog/", NotificationlogAPI.as_view(), name="company-subscription-notificationlog"),

      #maintance and login activity log api
       path("api/admin/mainatanance-login-activitylog/", CombinedActivityLogAPI.as_view(), name="mainatanance-login-activitylog"),



    ##Company subscription API admin panel
    path("api/admin/company-subscription/", CompanySubscriptionAPI.as_view(), name="company-subscription-list"),
     path("api/admin/company-subscription/<int:id>/", CompanySubscriptionAPI.as_view(), name="company-subscription-list"),

    ##Activity Master
    ##Activity Master

    path('api/activity/list/',        GetActivityList.as_view()),
    path('api/activity',         ActivityMasAPI.as_view()),
    path('api/activity/<int:id>/', ActivityMasDetailAPI.as_view()),
    path('api/activity_sb/',          GetActivitySB.as_view()),
    path('api/key_activity_sb/',       GetKeyActivitySB.as_view()),
    

    ##Activity Master
    ##Activity Master

    path('api/size_group_sb/',          GetSizeGroupSB.as_view()),
    


    # Karthik - planner
    # Karthik - planner
    path('api/planner/team/list/',        GetTeamsList.as_view()),
    path('api/planner/team',         TeamsModelAPI.as_view()),
    path('api/planner/team/<id>/', TeamsDetailAPI.as_view()),
    path('api/planner/team_sb/',          GetTeamsSB.as_view()),
    path('api/planner/users_sb/',          GetUserSBPl.as_view()),

    
    path('api/planner/istyle/list/',        GetIstyleList.as_view()),
    path('api/planner/istyle',         IstyleModelAPI.as_view()),
    path('api/planner/istyle/<id>/', IstyleDetailAPI.as_view()),
    path('api/planner/istyle_sb/',          IstyleSB.as_view()),


    path("api/planner/list_user/",listUsers.as_view()), 
    path("api/planner/get_user_config/<int:user_id>/",getUserConfig.as_view()), 
    path("api/planner/save_config/",SaveUserConfig.as_view()), 

    path("api/planner/save_pconfig/",SaveProductConfig.as_view()), 
    path("api/planner/get_pconfig/",getProductConfig.as_view()), 

    
    path("api/planner/list_cmp/",listCompany.as_view()), 
    path("api/planner/get_cmp_config/<int:cmp_id>/",getCmpConfig.as_view()), 
    path("api/planner/save_cmp_config/",SaveCmpConfig.as_view()), 

    
    path("api/planner/pl_itemplate_mas/",          PlInstantTemplateMasAPI.as_view()),
    path("api/planner/pl_itemplate_mas/<int:id>/", PlInstantTemplateMasDetailAPI.as_view()),
    path("api/planner/pl_itemplate_mas/list/",     PlInstantTemplateMasListAPI.as_view()),
    path("api/planner/pl_inst_tem_act/<int:pk>/",  PlInstantTemplateActivityGetAPI.as_view()),
    path("api/planner/pl_inst_tem_act_save/",      PlInstantTemplateActivitySaveAPI.as_view()),
    path('api/planner/is_temp_sb/',                 GetITemplateSB.as_view()),
    path('api/planner/get_tmp_act/<int:template_mas_id>/<int:cmp_id>/',  GetInstantTmpData.as_view()),


    path('api/planner/save_itask/',          SaveInstantTask.as_view()),
    path('api/planner/list_itask/',          getInstantTaskList.as_view()), 
    path('api/planner/get_itask/<int:id>/',          GetInstantMasData.as_view()),
    path('api/planner/delete_itask/<int:id>/',          DeleteItaskData.as_view()),
    path('api/planner/update_app/<int:plan_id>/<int:value>/',          UpdateApp.as_view()),
    path('api/planner/list_itask_app/',          getInstantTaskListApp.as_view()),

  
    path('api/planner/update_itask/',          UpdateITask.as_view()),    
    path('api/planner/get_itask_cmp/<int:id>/',          GetInstantMasCompData.as_view()),
    path('api/planner/get_task_info/<int:id>/',          GetTaskInfo.as_view()),
    path('api/planner/get_act_info/<int:id>/<str:type>/',          getActivityInfo.as_view()),

    
    path('api/planner/list_usertasks/',          ListUserInstantTasks.as_view()), 
    path('api/planner/get_qr_data/',          GetQrData.as_view()), 
    path('api/planner/start_task_qr/',          StartTaskViaQr.as_view()), 
    path('api/planner/reject_task_qr/',          RejectTaskViaQr.as_view()), 

    path('api/planner/get_main_task_info/<int:id>/',          GeMainTaskInfo.as_view()), 
    path('api/planner/save_act_entry/',          saveActEntry.as_view()), 


    path('api/planner/res_users/<int:res_id>/',  GetUserForRes.as_view()), 

    # Karthik - planner
    # Karthik - planner

    ##Template Master
    ##Template Master

   
    path("api/pl_template_mas/",          PlTemplateMasAPI.as_view()),
    path("api/pl_template_mas/<int:id>/", PlTemplateMasDetailAPI.as_view()),
    path("api/pl_template_mas/list/",     PlTemplateMasListAPI.as_view()),
    path("api/pl_template_sb/",                       PlTemplateSBAPI.as_view()),
    path("api/pl_template_activity/<int:pk>/",        PlTemplateActivityGetAPI.as_view()),
    path("api/pl_template_activity_clone/<int:pk>/",  PlTemplateActivityCloneAPI.as_view()),
    path("api/pl_template_activity_save/",            PlTemplateActivitySaveAPI.as_view()),

    path("api/work-orders/",                              MaintenanceRequestListCreateAPI.as_view(), name="work-order-list-create"),
    path("api/work-orders/<int:pk>/",                     MaintenanceRequestDetailAPI.as_view(),     name="work-order-detail"),
    path("api/work-orders/<int:pk>/assign/",              MaintenanceRequestAssignAPI.as_view(),     name="work-order-assign"),
    path("api/work-orders/<int:pk>/status/",              MaintenanceRequestStatusAPI.as_view(),     name="work-order-status"),
    path("api/work-orders/<int:pk>/logs/",                MaintenanceRequestLogsAPI.as_view(),       name="work-order-logs"),
    path("api/work-orders/<int:pk>/close/",               MaintenanceRequestCloseAPI.as_view(),      name="work-order-close"),
    path("api/work-orders/<int:pk>/parts/",               MaintenancePartsUsageAPI.as_view(),        name="work-order-parts"),
    path("api/work-orders/<int:pk>/attachments/",         MaintenanceAttachmentAPI.as_view(),        name="work-order-attachments"),
    path("api/work-orders/<int:pk>/checklists/",          MaintenanceRequestChecklistUpdateAPI.as_view(), name="work-order-checklists"),
    # Technicians & Spare Parts
    path("api/technicians/",                              TechnicianListAPI.as_view(),               name="technician-list"),
    path("api/spare-parts/",                              SparePartListAPI.as_view(),                name="spare-part-list"),
    # Asset Maintenance History
    path("api/assets/<int:asset_id>/maintenance-history/", MaintenanceHistoryAPI.as_view(),          name="maintenance-history"),

    # Schedule CRUD
    path("api/schedules/",                          MaintenanceScheduleListCreateAPI.as_view(), name="schedule-list-create"),
    path("api/schedules/alerts/",                   ScheduleAlertAPI.as_view(),                 name="schedule-alerts"),
    path("api/schedules/run-now/",                  RunSchedulerNowAPI.as_view(),               name="schedule-run-now"),
    path("api/schedules/<int:pk>/",                 MaintenanceScheduleDetailAPI.as_view(),     name="schedule-detail"),
    path("api/schedules/<int:pk>/logs/",            ScheduleLogsAPI.as_view(),                  name="schedule-logs"),
    path("api/schedule-logs/",                      AllScheduleLogsAPI.as_view(),               name="all-schedule-logs"),

    # Checklist Execution
    path("api/checklist/asset/<int:asset_id>/",     AssetChecklistDetailsAPI.as_view(),         name="checklist-asset-details"),
    path("api/checklist/create/",                   ChecklistExecutionCreateAPI.as_view(),      name="checklist-execution-create"),
    path("api/checklist/update/<int:pk>/",          ChecklistExecutionUpdateAPI.as_view(),      name="checklist-execution-update"),
    path("api/checklist/list/",                     ChecklistExecutionListAPI.as_view(),        name="checklist-execution-list"),
    path("api/checklist/details/<int:pk>/",         ChecklistExecutionDetailAPI.as_view(),      name="checklist-execution-detail"),
    path("api/checklist/status/<int:pk>/",          ChecklistExecutionStatusAPI.as_view(),      name="checklist-execution-status"),



    ##Planning
    ##Planning

    path("api/pl_cbr_sb/",                           PlCbrSBForPlanAPI.as_view()),
    path("api/pl_clone_cbr_sb/",                     PlCloneCbrSBForPlanAPI.as_view()),
    path("api/plan/cbr_det/<int:cbr_id>/",           GetCbrDetAPI.as_view()),
    path("api/pl_template_sb_plan/",                 PlTemplateSBForPlanAPI.as_view()),
    path("api/pl_get_activity_src_date/",            GetActivitySrcDateAPI.as_view()
),
    path('api/template_activity/<int:template_id>/<int:fin_year>/<int:cbr_id>/', GetTemplateActivityAPI.as_view(), name='get-template-activity'),
    path('api/planning/save/', AddPlanningAPI.as_view(), name='add-planning'),

    path('api/planning/<int:plan_id>/',                         GetPlanningAPI.as_view(),                name='get-planning'),
    path('api/planning/clone/<int:cbr_id>/<int:current_cbr_id>/', GetClonePlanningDetAPI.as_view(),      name='get-clone-planning-with-current'),
    path('api/planning/delete/<int:plan_id>/',                  DeletePlanningAPI.as_view(),              name='delete-planning'),
    path('api/planning/manual-update/',                         UpdateManualPlanningDatesAPI.as_view(),   name='update-manual-planning'),
    path('api/planning/auto-update/<int:plan_id>/',             UpdateAutoPlanningDatesAPI.as_view(),     name='update-auto-planning'),
    path('api/planning/list/', ListPlanEntryAPI.as_view(), name='list-plan-entry'),
    
    path('api/todo/list/', GetToDoListAPI.as_view(), name='todo-list'),
    path('api/pl_sample_cost_entry/',PlSampleCostEntryAPI.as_view(), name='pl-sample-cost-entry'),
    path('api/pl_sample_cost_entry/list/', PlSampleCostEntryListAPI.as_view(),name='pl-sample-cost-entry-list'),
    path('api/pl_sample_cost_entry/<str:date>/', PlSampleCostEntryDetailAPI.as_view(),name='pl-sample-cost-entry-detail'),
    path('api/pl_sample_cost_entry/view/<str:date>/', PlSampleCostEntryViewAPI.as_view(), name='pl-sample-cost-entry-view'),

    # path('api/cbr/activity-completion/list/', ListCbrEntryForActivityCompletionAPI.as_view(), name='cbr-activity-completion-list'),
    # path('api/cbr/todo/responsible/<int:cbr_id>/', GetCbrToDoListForResponsibleDataAPI.as_view(), name='cbr-todo-responsible'),
    # path('api/activity/info/<int:save_ud>/', GetActivityInfoAPI.as_view(), name='activity-info'),

    path('api/cbr/activity-completion/list/', getTaskMasList.as_view(), name='cbr-activity-completion-list'),
    path('api/cbr/todo/responsible/<int:id>/', GetPlanCompData.as_view(), name='cbr-todo-responsible'),
    path('api/activity/info/<int:save_ud>/', GetActivityInfoAPI.as_view(), name='activity-info'),

    path('api/admin/export/<int:tenant_id>/', CompanyDatabaseExportAPIView.as_view(), name='company-db-export'),
    path('api/admin/export/status/<int:job_id>/', export_status),


    ##Reports
    ##Reports

    path('api/planner/tanda-summary/',GetTandASummaryData.as_view(),name='tanda_summary'),
    path('api/planner/mm_delay_report/',GetMMWiseDelayStatusDataAPI.as_view(),name='mm_delay_report'),
    path('api/planner/order_progress/',GetOrderProgressData.as_view(),name='order_progress_report'),
    path('api/planner/order_progress/tanda/',GetOrderProgressTandAData.as_view(),name='order_progress_tanda_report'),
    path('api/planner/save_order_progress_mom/',SaveOrderProgressMom.as_view(),name='save_order_progress_mom'),
    path('api/planner/get_order_progress_mom/',GetOrderProgressMom.as_view(),name='get_order_progress_mom'),
    path('api/planner/get_order_progress_mom_mm_wise_delay/',GetOrderProgressMomMMWiseDelay.as_view(),name='get_order_progress_mom_mm_wise_delay'),
    path('api/planner/get_order_progress_mom_all/',GetOrderProgressMomAll.as_view(),name='get_order_progress_mom_all'),
      path('api/planner/mm_wise_dealy/tanda/',GetMMWiseDelayTandAData.as_view(),name='mm_wise_delay_tanda_report'),

    ##Reports
    ##Reports
    ##Reports

    ##Scheduler
    ##Scheduler

    path('api/planner/scheduler_for_tna/',UpdateTasksInScheduler.as_view(),name='scheduler_tanda'),
    path('api/planner/scheduler_for_instant_tasks/',UpdateInstantActivityStatus.as_view(),name='scheduler_instant'),

    ##Scheduler
    ##Scheduler

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)