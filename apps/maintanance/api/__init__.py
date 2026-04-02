from .asset_api import (
    AssetListCreateAPI, AssetDetailAPI,
    AssetCategoryListAPI, AssetModelListAPI, VendorListAPI,
    LocationListAPI, DepartmentListAPI, UserListAPI,
    GenerateAssetTagAPI, GenerateQRCodeAPI, FetchQRCodeAPI,
    AssetDocumentUploadAPI, AssetDocumentDeleteAPI,
    CalculateDepreciationAPI, DepreciationHistoryAPI,
    ValidatePurchaseOrderAPI, AssetBulkUploadAPI, AssetReportAPI,
    UserMasterListCreateAPI, UserMasterDetailAPI
)

from .master_api import (
    ModelNumberMasterListCreateAPI, ModelNumberMasterDetailAPI,
    LocationMasterListCreateAPI, LocationMasterDetailAPI,
    DepartmentMasterListCreateAPI, DepartmentMasterDetailAPI,
    ModelNumberBulkUploadAPI, LocationBulkUploadAPI
)
