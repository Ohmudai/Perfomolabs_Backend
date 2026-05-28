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
    RequisitionCanApproveAPI,
)

from .master_api import (
    ModelNumberMasterListCreateAPI, ModelNumberMasterDetailAPI,
    LocationMasterListCreateAPI, LocationMasterDetailAPI,
    DepartmentMasterListCreateAPI, DepartmentMasterDetailAPI,
    ModelNumberBulkUploadAPI, LocationBulkUploadAPI,
    DefectTypeMasterListCreateAPI, DefectTypeMasterDetailAPI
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

from .checklist_api import (
    AssetChecklistDetailsAPI,
    ChecklistExecutionCreateAPI,
    ChecklistExecutionUpdateAPI,
    ChecklistExecutionListAPI,
    ChecklistExecutionDetailAPI,
    ChecklistExecutionStatusAPI,
)

