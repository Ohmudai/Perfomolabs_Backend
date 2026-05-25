from .asset_api import (
    AssetListCreateAPI, AssetDetailAPI,
    AssetCategoryListAPI, AssetModelListAPI, VendorListAPI,
    LocationListAPI, DepartmentListAPI, UserListAPI,
    GenerateAssetTagAPI, GenerateQRCodeAPI, FetchQRCodeAPI,
    AssetDocumentUploadAPI, AssetDocumentDeleteAPI,
    CalculateDepreciationAPI, DepreciationHistoryAPI,
    ValidatePurchaseOrderAPI, AssetBulkUploadAPI, AssetReportAPI,
    POApproveAPI,
    GRNListCreateAPI, GRNDetailAPI,
    QCInspectAPI,
    InventoryStockAPI,
    GoodsIssueListCreateAPI,
    PurchaseRequisitionListCreateAPI, PurchaseRequisitionDetailAPI, GeneratePRNumberAPI,
)

from .master_api import (
    ModelNumberMasterListCreateAPI, ModelNumberMasterDetailAPI,
    LocationMasterListCreateAPI, LocationMasterDetailAPI,
    DepartmentMasterListCreateAPI, DepartmentMasterDetailAPI,
    ModelNumberBulkUploadAPI, LocationBulkUploadAPI
)

from .maintenance_api import (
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

from .scheduler_api import (
    MaintenanceScheduleListCreateAPI,
    MaintenanceScheduleDetailAPI,
    ScheduleLogsAPI,
    AllScheduleLogsAPI,
    RunSchedulerNowAPI,
    ScheduleAlertAPI,
)
