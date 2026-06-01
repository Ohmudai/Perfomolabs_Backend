from django.db import models
from django.core.exceptions import ValidationError
 
from core.models.user.users import User
from core.models import Tenant, Company, Role, Department
 
# ================= COMMON BASE =================
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
 
    class Meta:
        abstract = True
 
 
# ================= TENANT =================
# class Tenant(models.Model):
#     name = models.CharField(max_length=191)
#     subdomain = models.CharField(max_length=100, unique=True)
 
#     def __str__(self):
#         return self.name
 
 
# ================= USERS =================
# class Role(BaseModel):
#     tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)
#     slug = models.SlugField()
#     permissions = models.JSONField()
#     is_system_role = models.BooleanField(default=False)
#     description = models.TextField(null=True, blank=True)
 
 
# class Permission(models.Model):
#     name = models.CharField(max_length=100)
#     slug = models.SlugField(unique=True)
#     module = models.CharField(max_length=100)
#     description = models.TextField(null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
 
 
# class Department(BaseModel):
#     tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
#     company = models.ForeignKey('Company', on_delete=models.CASCADE)
 
#     name = models.CharField(max_length=191)
#     code = models.CharField(max_length=50)
 
#     manager = models.ForeignKey(
#         'User',
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='managed_departments'   
#     )
 
#     cost_center_code = models.CharField(max_length=50, null=True, blank=True)
#     description = models.TextField(null=True, blank=True)
#     is_active = models.BooleanField(default=True)
 
 
# class User(BaseModel):
#     tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
#     email = models.EmailField(unique=True)
#     password_hash = models.CharField(max_length=191)
 
#     first_name = models.CharField(max_length=100)
#     last_name = models.CharField(max_length=100)
 
#     role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
 
#     department = models.ForeignKey(
#         Department,
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='users'   
#     )
 
#     status = models.CharField(max_length=50)
#     two_factor_enabled = models.BooleanField(default=False)
 
#     phone_number = models.CharField(max_length=20, null=True, blank=True)
#     avatar_url = models.URLField(null=True, blank=True)
 
#     last_login_at = models.DateTimeField(null=True, blank=True)
 
 
# ================= ORGANIZATION =================
# class Company(BaseModel):
#     # tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
#     name = models.CharField(max_length=191)
#     company_type = models.CharField(max_length=100)
#     code = models.CharField(max_length=50)
 
#     tax_id = models.CharField(max_length=100, null=True, blank=True)
#     registration_number = models.CharField(max_length=100, null=True, blank=True)
 
#     is_primary = models.BooleanField(default=False)
 
#     address = models.TextField()
#     phone = models.CharField(max_length=20)
#     email = models.EmailField()
#     website = models.URLField(null=True, blank=True)
 
 
class Location(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
 
    name = models.CharField(max_length=191)
    building_name = models.CharField(max_length=191, null=True, blank=True)
    floor_number = models.CharField(max_length=50, null=True, blank=True)
    room_number = models.CharField(max_length=50, null=True, blank=True)
 
    # Enhanced location fields
    unit = models.CharField(max_length=100, null=True, blank=True)
    line = models.CharField(max_length=100, null=True, blank=True)
    office = models.CharField(max_length=100, null=True, blank=True)
    utility = models.CharField(max_length=100, null=True, blank=True)
 
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
 
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
 
    address = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
 
 
# ================= ASSET CORE =================
class AssetCategory(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    code = models.CharField(max_length=50)
    category_type = models.CharField(max_length=100)

    requires_maintenance = models.BooleanField(default=False)
    maintenance_frequency_days = models.IntegerField(null=True, blank=True)

    description = models.TextField(null=True, blank=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

    is_active = models.BooleanField(default=True)
 
 
class Vendor(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    name = models.CharField(max_length=191)
    vendor_type = models.CharField(max_length=100)
 
    contact_person = models.CharField(max_length=191)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
 
    address = models.TextField()
    website = models.URLField(null=True, blank=True)
 
    payment_terms = models.TextField(null=True, blank=True)
    tax_id = models.CharField(max_length=100, null=True, blank=True)
 
    rating = models.FloatField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
 
    is_active = models.BooleanField(default=True)
 
 
class AssetModel(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    category = models.ForeignKey(AssetCategory, on_delete=models.CASCADE)
    oem_vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True, blank=True)
 
    manufacturer = models.CharField(max_length=191)
 
    model_name = models.CharField(max_length=191)
    model_number = models.CharField(max_length=100)
    asset_name = models.CharField(max_length=191, null=True, blank=True)
 
    specifications = models.JSONField(null=True, blank=True)
 
    default_warranty_months = models.IntegerField()
    weight = models.FloatField(null=True, blank=True)
    dimensions = models.CharField(max_length=191, null=True, blank=True)
 
    image_url = models.URLField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
 
    is_active = models.BooleanField(default=True)
 
    class Meta:
        unique_together = ['tenant', 'model_number']
        indexes = [
            models.Index(fields=['model_number'], name='idx_model_number'),
        ]
 
    def __str__(self):
        return f"{self.model_number} - {self.model_name}"
 
 
# ================= MAIN ASSET =================
class Asset(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    asset_tag = models.CharField(max_length=100, unique=True)
    qr_code = models.CharField(max_length=191, null=True, blank=True)
 
    name = models.CharField(max_length=191)
    serial_number = models.CharField(max_length=191, null=True, blank=True)
 
    category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True)
    model = models.ForeignKey(AssetModel, on_delete=models.SET_NULL, null=True)
    vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True)
 
    # Purchase
    purchase_date = models.DateField(null=True, blank=True)
    purchase_price = models.FloatField(null=True, blank=True)
    invoice_number = models.CharField(max_length=100, null=True, blank=True)
    purchase_order_number = models.CharField(max_length=100, null=True, blank=True)
 
    warranty_start = models.DateField(null=True, blank=True)
    warranty_end = models.DateField(null=True, blank=True)
    is_under_warranty = models.BooleanField(default=False)
    amc_contract = models.CharField(max_length=191, null=True, blank=True)
 
    # Depreciation
    depreciation_method = models.CharField(max_length=100)
    depreciation_rate = models.FloatField()
    useful_life = models.IntegerField()
    salvage_value = models.FloatField()
 
    current_value = models.FloatField(null=True, blank=True)
    accumulated_depreciation = models.FloatField(null=True, blank=True)
 
    # Status
    status = models.CharField(max_length=50)
    condition = models.CharField(max_length=50)
 
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True)
    assigned_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
 
    # Physical placement within a location
    floor = models.CharField(max_length=100, null=True, blank=True)
    line = models.CharField(max_length=100, null=True, blank=True)
 
    # Tracking
    last_maintenance_date = models.DateField(null=True, blank=True)
    next_maintenance_date = models.DateField(null=True, blank=True)
    last_scan = models.DateTimeField(null=True, blank=True)
 
    notes = models.TextField(null=True, blank=True)
 
    # Installation
    installation_status = models.CharField(max_length=50, null=True, blank=True)
    installed_by = models.CharField(max_length=191, null=True, blank=True)
 
    # Goods Receipt
    gr_date = models.DateField(null=True, blank=True)
 
    class Meta:
        db_table = 'asset'
        indexes = [
            models.Index(fields=["asset_tag"], name="idx_asset_tag"),
            models.Index(fields=["serial_number"], name="idx_serial_number"),
            models.Index(fields=["qr_code"], name="idx_qr_code"),
            models.Index(fields=["category"], name="idx_asset_category"),
            models.Index(fields=["status"], name="idx_asset_status"),
        ]
 
    def __str__(self):
        return f"{self.asset_tag} - {self.name}"
    
    def save(self, *args, **kwargs):
        if self.model:
            self.category = self.model.category
            self.vendor = self.model.oem_vendor
 
        super().save(*args, **kwargs)
    
    def clean(self):
        if self.model:
            if self.category and self.category != self.model.category:
                raise ValidationError("Category must match selected model")
            if self.vendor and self.vendor != self.model.oem_vendor:
                raise ValidationError("Vendor must match selected model's OEM vendor")
 
 
class AssetDocument(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
 
    document_type = models.CharField(max_length=100)
    document_name = models.CharField(max_length=191)
 
    file_url = models.URLField()
    file_size = models.IntegerField()
    mime_type = models.CharField(max_length=100)
 
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
 
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
 
class DefectType(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    name = models.CharField(max_length=255)
    defect_code = models.CharField(max_length=50, null=True, blank=True)
    asset_category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_defect_types')

    class Meta:
        unique_together = [('tenant', 'name')]

    def __str__(self):
        return self.name
 
 
# ================= MOVEMENT =================
class AssetMovement(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
 
    TRANSFER_TYPE_CHOICES = [
        ('Permanent', 'Permanent'),
        ('Temporary', 'Temporary'),
        ('Return', 'Return'),
    ]
    transfer_type = models.CharField(max_length=20, choices=TRANSFER_TYPE_CHOICES)
 
    # Transfer Category: classifies the kind of movement
    TRANSFER_CATEGORY_CHOICES = [
        ('Unit to Unit', 'Unit to Unit'),
        ('Internal Transfer', 'Internal Transfer'),
        ('External Transfer', 'External Transfer'),
    ]
    transfer_category = models.CharField(
        max_length=50, choices=TRANSFER_CATEGORY_CHOICES, null=True, blank=True
    )
 
    from_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        related_name='transfer_from'
    )
    to_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        related_name='transfer_to'
    )
 
    # Source location details (unit / floor / line / department)
    from_unit = models.CharField(max_length=100, null=True, blank=True)
    from_floor = models.CharField(max_length=100, null=True, blank=True)
    from_line = models.CharField(max_length=100, null=True, blank=True)
    from_department = models.CharField(max_length=191, null=True, blank=True)
 
    # Destination location details (unit / floor / line / department)
    to_unit = models.CharField(max_length=100, null=True, blank=True)
    to_floor = models.CharField(max_length=100, null=True, blank=True)
    to_line = models.CharField(max_length=100, null=True, blank=True)
    to_department = models.CharField(max_length=191, null=True, blank=True)
 
    transfer_date = models.DateTimeField(null=True, blank=True)
    return_date = models.DateField(null=True, blank=True)
    reason = models.TextField(null=True, blank=True)
    condition_before = models.CharField(max_length=50, null=True, blank=True)
    rejection_comment = models.TextField(null=True, blank=True)
 
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Received', 'Received'),
        ('Completed', 'Completed'),
    ]
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
 
    received_at = models.DateTimeField(null=True, blank=True)
 
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='approved_transfers'
    )
 
    def __str__(self):
        return f"{self.asset.asset_tag} - {self.transfer_type}"
 
 
class AssetRequisition(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    requisition_no = models.CharField(max_length=100, unique=True)
 
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    requester_location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='requisitions'
    )
 
    request_date = models.DateTimeField(auto_now_add=True)
 
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Pending', 'Pending'),
        ('MM_Approved', 'MM Approved'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')
 
    APPROVAL_STEP_CHOICES = [
        (0, 'Not Submitted'),
        (1, 'Pending MM Approval'),
        (2, 'Pending Global Approval'),
        (3, 'Fully Approved'),
    ]
    approval_step = models.IntegerField(default=0, null=True, blank=True)
 
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='approved_requisitions'
    )
    approval_comment = models.TextField(null=True, blank=True)
 
    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Urgent', 'Urgent'),
    ]
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES)
 
    PURPOSE_CHOICES = [
        ('New Hire', 'New Hire'),
        ('Replacement', 'Replacement'),
        ('Additional', 'Additional'),
        ('Project', 'Project'),
    ]
    purpose = models.CharField(max_length=50, choices=PURPOSE_CHOICES)
 
    justification = models.TextField(null=True, blank=True)
    expected_delivery_date = models.DateField(null=True, blank=True)
    special_requirements = models.TextField(null=True, blank=True)
 
    attachments = models.JSONField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
 
    def save(self, *args, **kwargs):
        if not self.requisition_no:
            last = AssetRequisition.objects.order_by('-id').first()
            number = 1 if not last else last.id + 1
            self.requisition_no = f"REQ-{number:05d}"
        super().save(*args, **kwargs)
 
    def __str__(self):
        return self.requisition_no
    
class AssetRequisitionItem(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    requisition = models.ForeignKey(
        AssetRequisition,
        on_delete=models.CASCADE,
        related_name='items'
    )
 
    asset_category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True, related_name='requisition_items')
    asset_sub_category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='requisition_sub_items')
    asset_model = models.ForeignKey(AssetModel, on_delete=models.SET_NULL, null=True)
 
    quantity_requested = models.IntegerField()
 
    def clean(self):
        if self.asset_model and self.asset_category:
            if self.asset_model.category != self.asset_category:
                raise ValidationError("Model must belong to selected category")
 
class DepreciationRecord(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='depreciation_records')
 
    period_start = models.DateField()
    period_end = models.DateField()
 
    depreciation_amount = models.FloatField()
    accumulated_depreciation = models.FloatField()
    book_value = models.FloatField()
 
    method = models.CharField(max_length=100)
    rate = models.FloatField()
 
    notes = models.TextField(null=True, blank=True)
 
    class Meta:
        db_table = 'depreciation_record'
        ordering = ['-period_end']
 
    def __str__(self):
        return f"{self.asset.asset_tag} - {self.period_start} to {self.period_end}"
 
 
class Notification(BaseModel):
    user = models.CharField(max_length=100)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
 
class NumberSequence(BaseModel):
    name = models.CharField(max_length=100)
    prefix = models.CharField(max_length=50)
    current_number = models.IntegerField(default=0)
 
 
# ================= AMC CONTRACT MASTER =================
class AMCContract(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    contract_number = models.CharField(max_length=100)
    vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True, blank=True)
 
    start_date = models.DateField()
    end_date = models.DateField()
 
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Expired', 'Expired'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    remarks = models.TextField(null=True, blank=True)
 
    is_active = models.BooleanField(default=True)
 
    class Meta:
        unique_together = ['tenant', 'contract_number']
        indexes = [
            models.Index(fields=['contract_number'], name='idx_amc_contract_number'),
        ]
 
    def __str__(self):
        return f"{self.contract_number} - {self.status}"
 
 
# ================= AMC MACHINE MAPPING =================
class AMCMachineMapping(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    amc_contract = models.ForeignKey(AMCContract, on_delete=models.CASCADE, related_name='machine_mappings')
    asset = models.ForeignKey(Asset, on_delete=models.SET_NULL, null=True, blank=True, related_name='amc_mappings')
    serial_number = models.CharField(max_length=191)
 
    is_active = models.BooleanField(default=True)
 
    class Meta:
        unique_together = [['tenant', 'serial_number', 'amc_contract'], ['tenant', 'asset', 'amc_contract']]
        indexes = [
            models.Index(fields=['serial_number'], name='idx_amc_serial_number'),
        ]
 
    def __str__(self):
        return f"{self.serial_number} -> {self.amc_contract.contract_number}"
 
 
# ================= DEPRECIATION MASTER =================
class DepreciationMaster(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    method = models.CharField(max_length=100)
    rate = models.FloatField()
    description = models.TextField(null=True, blank=True)
 
    is_active = models.BooleanField(default=True)
 
    class Meta:
        # unique_together = ['tenant', 'method']
         unique_together = ['method']
 
    def __str__(self):
        return f"{self.method} - {self.rate}%"
 
 
# ================= ACTIVITY LOG =================
class ActivityLog(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, null=True, blank=True)
    user = models.CharField(max_length=191)
    action = models.CharField(max_length=50)  # CREATE, UPDATE, DELETE
    module = models.CharField(max_length=100)
    record_id = models.IntegerField(null=True, blank=True)
    data_before = models.JSONField(null=True, blank=True)
    data_after = models.JSONField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['module'], name='idx_log_module'),
            models.Index(fields=['action'], name='idx_log_action'),
            models.Index(fields=['timestamp'], name='idx_log_timestamp'),
        ]
 
    def __str__(self):
        return f"{self.user} - {self.action} - {self.module} at {self.timestamp}"
 
 
# ================= PURCHASE ORDER =================
 
class PurchaseOrder(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
 
    # 1. Company Header (configurable)
    company_name = models.CharField(max_length=255, null=True, blank=True)
    company_pan = models.CharField(max_length=50, null=True, blank=True)
    company_cin = models.CharField(max_length=100, null=True, blank=True)
    company_gstin = models.CharField(max_length=50, null=True, blank=True)
 
    # 2. Vendor Details
    vendor = models.ForeignKey(
        Vendor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='purchase_orders'
    )
    vendor_name = models.CharField(max_length=255, null=True, blank=True)
    vendor_address = models.TextField(null=True, blank=True)
    vendor_state = models.CharField(max_length=100, null=True, blank=True)
    vendor_pin_code = models.CharField(max_length=20, null=True, blank=True)
    vendor_gstin = models.CharField(max_length=50, null=True, blank=True)
    vendor_code = models.CharField(max_length=100, null=True, blank=True)  # Customer-assigned Vendor ID
 
    # 3. Purchase Order Info
    po_number = models.CharField(max_length=100, unique=True)
    po_date = models.DateField(null=True, blank=True)
    quotation_number = models.CharField(max_length=100, null=True, blank=True)
    quotation_date = models.DateField(null=True, blank=True)
 
    # 4. Shipping Details
    ship_to = models.TextField(null=True, blank=True)
    MODE_OF_DISPATCH_CHOICES = [
        ('Road', 'Road'),
        ('Air', 'Air'),
        ('Courier', 'Courier'),
        ('Rail', 'Rail'),
        ('Sea', 'Sea'),
    ]
    mode_of_dispatch = models.CharField(
        max_length=50, choices=MODE_OF_DISPATCH_CHOICES, null=True, blank=True
    )
    valid_upto = models.DateField(null=True, blank=True)
    payment_terms = models.TextField(null=True, blank=True)
    po_creation_date = models.DateField(null=True, blank=True)
 
    # 6. Summary Section (auto-calculated, stored for reference)
    total_quantity = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    total_taxable_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_cgst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_sgst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_igst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=15, decimal_places=2, default=0)
 
    # 7. Amount in Words
    amount_in_words = models.TextField(null=True, blank=True)
 
    # 8. Terms & Conditions
    terms_payment = models.TextField(null=True, blank=True)
    terms_delivery = models.TextField(null=True, blank=True)
    terms_taxes = models.TextField(null=True, blank=True)
    terms_freight = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
 
    # 9. Approval Section
    prepared_by = models.CharField(max_length=255, null=True, blank=True)
    approved_by_name = models.CharField(max_length=255, null=True, blank=True)
    accepted_by = models.CharField(max_length=255, null=True, blank=True)
 
    # Status
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Submitted', 'Submitted'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Cancelled', 'Cancelled'),
        ('Closed', 'Closed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')

    # ── Inventory Workflow ──────────────────────────────────────────────────────
    WORKFLOW_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'APPROVED'),
        ('CLOSED', 'Closed'),
    ]
    workflow_status = models.CharField(
        max_length=20, choices=WORKFLOW_STATUS_CHOICES, default='PENDING'
    )
    workflow_approved_at = models.DateTimeField(null=True, blank=True)
 
    # Document Type — Standard PO or Asset Purchase Order
    DOCUMENT_TYPE_CHOICES = [
        ('Standard', 'Standard'),
        ('Asset', 'Asset Purchase Order'),
    ]
    document_type = models.CharField(
        max_length=20, choices=DOCUMENT_TYPE_CHOICES, default='Standard'
    )
 
    # Asset PO Organizational Data (populated when document_type = 'Asset')
    account_assignment = models.CharField(max_length=10, null=True, blank=True)  # 'A' for Asset
    asset_number = models.CharField(max_length=100, null=True, blank=True)
    purchasing_organization = models.CharField(max_length=100, null=True, blank=True)
    purchasing_group = models.CharField(max_length=100, null=True, blank=True)
    company_code = models.CharField(max_length=50, null=True, blank=True)
    plant_id = models.CharField(max_length=100, null=True, blank=True)
 
    def save(self, *args, **kwargs):
        if not self.po_number:
            last = PurchaseOrder.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.po_number = f"PO-{number:06d}"
        super().save(*args, **kwargs)
 
    def __str__(self):
        return self.po_number
 
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['po_number'], name='idx_po_number'),
            models.Index(fields=['status'], name='idx_po_status'),
            models.Index(fields=['document_type'], name='idx_po_doc_type'),
        ]
 
 
class PurchaseOrderItem(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.CASCADE, related_name='items'
    )
 
    # 5. Item Details
    sno = models.IntegerField(default=1)
    hsn_code = models.CharField(max_length=50, null=True, blank=True)
    item_description = models.TextField()
    specification = models.TextField(null=True, blank=True)
    quantity = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    unit = models.CharField(max_length=50, null=True, blank=True)  # Nos, Kg, Ltrs, Mtr, etc.
    rate = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    taxable_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)  # qty × rate
 
    # Tax Fields (per item)
    cgst_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    cgst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    sgst_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    sgst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    igst_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    igst_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
 
    class Meta:
        ordering = ['sno']
 
    def __str__(self):
        return f"{self.purchase_order.po_number} - Item {self.sno}"
 
 
# ================= PURCHASE REQUISITION (ASSET) =================

class PurchaseRequisition(models.Model):
    """
    Purchase Requisition for Asset procurement.
    Replaces the PO creation flow — requestors submit a PR which then
    gets approved and converted to a PO by the procurement team.
    """
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    # Auto-generated PR number
    pr_number = models.CharField(max_length=50, unique=True)

    # 1. Requestor Information
    requestor_name = models.CharField(max_length=191)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='purchase_requisitions'
    )
    contact_details = models.CharField(max_length=191, null=True, blank=True)
    date_of_request = models.DateField(null=True, blank=True)

    # 2. Asset Details — FK to existing Asset (e.g. the asset being replaced)
    asset = models.ForeignKey(
        Asset, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='purchase_requisitions',
        help_text='Link to an existing Asset record (e.g. the asset being replaced)'
    )
    asset_name = models.CharField(
        max_length=255,
        help_text='Asset name / description, e.g. Laptop – Dell Latitude 7440'
    )
    asset_type = models.ForeignKey(
        AssetCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='purchase_requisitions',
        help_text='Asset type / category (e.g. IT Equipment, Furniture, Vehicle)'
    )
    quantity_required = models.PositiveIntegerField(default=1)
    specifications = models.TextField(null=True, blank=True,
        help_text='Specifications or model number')
    serial_number_of_replaced = models.CharField(
        max_length=191, null=True, blank=True,
        help_text='Serial number of asset being replaced (if applicable)'
    )

    # 3. Purpose / Justification
    reason_for_purchase = models.TextField(
        help_text='Reason for purchase, e.g. Replacement of old printer'
    )
    expected_usage = models.TextField(
        null=True, blank=True,
        help_text='Expected usage or department allocation'
    )

    # 4. Financial Details
    estimated_cost_per_unit = models.DecimalField(
        max_digits=15, decimal_places=2, default=0
    )
    total_estimated_cost = models.DecimalField(
        max_digits=15, decimal_places=2, default=0,
        help_text='Auto-calculated: quantity × estimated cost per unit'
    )
    budget_code = models.CharField(
        max_length=100, null=True, blank=True,
        help_text='Budget code / cost center'
    )
    preferred_vendor = models.ForeignKey(
        Vendor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='preferred_in_requisitions',
        help_text='Preferred vendor or supplier (optional at requisition stage)'
    )
    preferred_vendor_name = models.CharField(
        max_length=255, null=True, blank=True,
        help_text='Free-text vendor name if not in master'
    )

    # 5. Delivery & Location
    delivery_address = models.TextField(
        null=True, blank=True,
        help_text='Delivery address (office or department)'
    )
    responsible_person = models.CharField(
        max_length=191, null=True, blank=True,
        help_text='Person responsible for receiving the asset'
    )

    # Workflow Status
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('PO_Created', 'PO Created'),
        ('Cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')

    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Urgent', 'Urgent'),
    ]
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Medium')

    notes = models.TextField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['pr_number'], name='idx_pr_number'),
            models.Index(fields=['status'], name='idx_pr_status'),
        ]

    def save(self, *args, **kwargs):
        if not self.pr_number:
            last = PurchaseRequisition.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.pr_number = f'PR-{number:06d}'
        # Auto-calculate total estimated cost
        if self.estimated_cost_per_unit and self.quantity_required:
            from decimal import Decimal
            self.total_estimated_cost = Decimal(str(self.estimated_cost_per_unit)) * self.quantity_required
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.pr_number} - {self.asset_name}'


# ================= MAINTENANCE MODULE =================

class Technician(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)

    TECHNICIAN_TYPE_CHOICES = [
        ('Internal', 'Internal'),
        ('Vendor', 'Vendor'),
    ]
    type = models.CharField(max_length=20, choices=TECHNICIAN_TYPE_CHOICES, default='Internal')

    AVAILABILITY_STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Busy', 'Busy'),
        ('On Leave', 'On Leave'),
        ('Inactive', 'Inactive'),
    ]
    availability_status = models.CharField(
        max_length=20, choices=AVAILABILITY_STATUS_CHOICES, default='Available'
    )

    vendor = models.ForeignKey(
        Vendor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='technicians'
    )

    is_active = models.BooleanField(default=True)

    def clean(self):
        if self.type == 'Vendor' and not self.vendor:
            raise ValidationError("Vendor technician must have a vendor assigned")

    def __str__(self):
        return f"{self.name} ({self.type})"


# Maintenance Request
class MaintenanceRequest(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    request_number = models.CharField(max_length=50, unique=True, null=True, blank=True)

    asset = models.ForeignKey(
        Asset, on_delete=models.CASCADE, related_name='maintenance_requests'
    )
    defect_type = models.ForeignKey(
        DefectType, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='maintenance_requests'
    )

    description = models.TextField()

    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Medium')

    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Assigned', 'Assigned'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Closed', 'Closed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')

    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='created_maintenance_requests'
    )
    assigned_to = models.ForeignKey(
        'TechnicianMaster', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_requests'
    )

    # SLA tracking
    sla_due_date = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if not self.request_number:
            last = MaintenanceRequest.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.request_number = f"MR-{number:05d}"
        super().save(*args, **kwargs)

        if is_new:
            try:
                from apps.maintanance.models import AssetChecklistMapping, ChecklistMaster, MaintenanceRequestChecklist
                active_mappings = AssetChecklistMapping.objects.filter(
                    asset=self.asset,
                    is_active=True,
                    deleted_at__isnull=True
                )
                if active_mappings.exists():
                    for mapping in active_mappings:
                        MaintenanceRequestChecklist.objects.get_or_create(
                            tenant=self.tenant,
                            maintenance_request=self,
                            checklist_master=mapping.checklist
                        )
                else:
                    if self.asset.category:
                        category_checklists = ChecklistMaster.objects.filter(
                            asset_category=self.asset.category,
                            status='Active',
                            deleted_at__isnull=True
                        )
                        for cl in category_checklists:
                            MaintenanceRequestChecklist.objects.get_or_create(
                                tenant=self.tenant,
                                maintenance_request=self,
                                checklist_master=cl
                            )
            except Exception:
                pass  # Do not block main request creation if checklist attachment fails

    def __str__(self):
        return f"{self.request_number} | {self.asset.asset_tag}"


# Logs
class MaintenanceLog(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    request = models.ForeignKey(
        MaintenanceRequest, on_delete=models.CASCADE, related_name='logs'
    )
    technician = models.ForeignKey(
        'TechnicianMaster', on_delete=models.SET_NULL, null=True,
        related_name='maintenance_logs'
    )

    work_notes = models.TextField()

    time_spent = models.PositiveIntegerField(
        null=True, blank=True, help_text="Time spent in minutes"
    )

    STATUS_UPDATE_CHOICES = [
        ('Open', 'Open'),
        ('Assigned', 'Assigned'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Closed', 'Closed'),
    ]
    status_update = models.CharField(
        max_length=20, choices=STATUS_UPDATE_CHOICES, null=True, blank=True
    )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Auto update request status
        if self.status_update:
            self.request.status = self.status_update
            self.request.save()

    def __str__(self):
        return f"Log for {self.request.request_number}"


# Attachments
class MaintenanceAttachment(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    request = models.ForeignKey(
        MaintenanceRequest, on_delete=models.CASCADE, related_name='attachments'
    )

    file = models.FileField(upload_to='maintenance/')

    FILE_TYPE_CHOICES = [
        ('before', 'Before'),
        ('after', 'After'),
        ('document', 'Document'),
    ]
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES)

    uploaded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='maintenance_attachments'
    )

    def __str__(self):
        return f"{self.file_type} - {self.request.request_number}"


# Spare Parts
class SparePart(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    part_number = models.CharField(max_length=100, null=True, blank=True)

    stock_quantity = models.PositiveIntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    vendor = models.ForeignKey(
        Vendor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='spare_parts'
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (Stock: {self.stock_quantity})"


# Parts Usage
class MaintenancePartsUsage(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    request = models.ForeignKey(
        MaintenanceRequest, on_delete=models.CASCADE, related_name='parts_usage'
    )
    part = models.ForeignKey(
        SparePart, on_delete=models.SET_NULL, null=True,
        related_name='usage_records'
    )

    quantity_used = models.PositiveIntegerField()
    total_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        if not self.part:
            raise ValidationError("Part is required")

        if self.quantity_used > self.part.stock_quantity:
            raise ValidationError("Insufficient stock")

        # Deduct stock
        self.part.stock_quantity -= self.quantity_used
        self.part.save()

        # Calculate cost
        self.total_cost = self.part.unit_cost * self.quantity_used

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.part} x{self.quantity_used}"


# Resolution
class MaintenanceResolution(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    request = models.OneToOneField(
        MaintenanceRequest, on_delete=models.CASCADE, related_name='resolution'
    )

    root_cause = models.TextField(null=True, blank=True)
    resolution_summary = models.TextField()

    resolved_by = models.ForeignKey(
        'TechnicianMaster', on_delete=models.SET_NULL, null=True,
        related_name='resolutions'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)

    closure_confirmed = models.BooleanField(default=False)

    def __str__(self):
        return f"Resolution for {self.request.request_number}"


# ================= MAINTENANCE SCHEDULER =================

class MaintenanceSchedule(BaseModel):
    """
    Maintenance Schedule - Defines periodic maintenance schedules for assets.
    The scheduler will check these records and auto-generate Maintenance Requests
    when next_due_date is reached.
    """
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    asset = models.ForeignKey(
        Asset, on_delete=models.CASCADE, related_name='maintenance_schedules'
    )

    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    frequency = models.CharField(
        max_length=20, choices=FREQUENCY_CHOICES,
        help_text='How often the maintenance should occur'
    )

    next_due_date = models.DateTimeField(
        help_text='Next scheduled maintenance date/time'
    )
    last_run_date = models.DateTimeField(
        null=True, blank=True,
        help_text='When the schedule was last executed'
    )

    SCHEDULE_STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Paused', 'Paused'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20, choices=SCHEDULE_STATUS_CHOICES, default='Active',
        help_text='Current status of the schedule'
    )

    # Optional fields for more control
    defect_type = models.ForeignKey(
        DefectType, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='maintenance_schedules',
        help_text='Default defect type for generated requests'
    )
    description = models.TextField(
        null=True, blank=True,
        help_text='Description of the scheduled maintenance task'
    )
    assigned_technician = models.ForeignKey(
        'TechnicianMaster', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='scheduled_maintenance',
        help_text='Default technician assignment for generated requests'
    )
    priority = models.CharField(
        max_length=20,
        choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')],
        default='Medium',
        help_text='Priority for generated maintenance requests'
    )

    class Meta:
        db_table = 'maintenance_schedule'
        indexes = [
            models.Index(fields=['next_due_date'], name='idx_schedule_next_due'),
            models.Index(fields=['status'], name='idx_schedule_status'),
            models.Index(fields=['frequency'], name='idx_schedule_frequency'),
            models.Index(fields=['asset'], name='idx_schedule_asset'),
        ]

    def __str__(self):
        return f"Schedule for {self.asset.asset_tag} ({self.frequency})"


class ScheduleLog(BaseModel):
    """
    Schedule Log - Records each execution of a maintenance schedule.
    Links to the generated Maintenance Request if one was created.
    """
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    schedule = models.ForeignKey(
        MaintenanceSchedule, on_delete=models.CASCADE, related_name='logs'
    )

    generated_request = models.ForeignKey(
        MaintenanceRequest, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='schedule_logs',
        help_text='The Maintenance Request generated by this schedule run'
    )

    run_date = models.DateTimeField(
        help_text='When this schedule execution occurred'
    )

    LOG_STATUS_CHOICES = [
        ('Success', 'Success'),
        ('Failed', 'Failed'),
        ('Skipped', 'Skipped'),
    ]
    status = models.CharField(
        max_length=20, choices=LOG_STATUS_CHOICES, default='Success',
        help_text='Result of the schedule execution'
    )

    error_message = models.TextField(
        null=True, blank=True,
        help_text='Error details if the execution failed'
    )
    remarks = models.TextField(
        null=True, blank=True,
        help_text='Additional notes about this execution'
    )

    class Meta:
        db_table = 'schedule_logs'
        ordering = ['-run_date']
        indexes = [
            models.Index(fields=['schedule'], name='idx_slog_schedule'),
            models.Index(fields=['run_date'], name='idx_slog_run_date'),
            models.Index(fields=['status'], name='idx_slog_status'),
        ]

    def __str__(self):
        return f"Log for {self.schedule} - {self.status}"


# ================= INVENTORY WORKFLOW =================

class GoodsReceiptNote(BaseModel):
    """GRN - linked to an APPROVED Purchase Order."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.CASCADE, related_name='grns'
    )

    grn_number = models.CharField(max_length=100, unique=True)
    vendor_name = models.CharField(max_length=255, null=True, blank=True)
    received_by = models.CharField(max_length=255, null=True, blank=True)
    received_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    GRN_STATUS_CHOICES = [
        ('PENDING_QC', 'Pending QC'),
        ('QC_COMPLETED', 'QC Completed'),
    ]
    status = models.CharField(max_length=20, choices=GRN_STATUS_CHOICES, default='PENDING_QC')

    def save(self, *args, **kwargs):
        if not self.grn_number:
            last = GoodsReceiptNote.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.grn_number = f'GRN-{number:06d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.grn_number

    class Meta:
        ordering = ['-created_at']


class GRNItem(BaseModel):
    """Line items for a GRN, sourced from PO items."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    grn = models.ForeignKey(GoodsReceiptNote, on_delete=models.CASCADE, related_name='items')

    po_item_sno = models.IntegerField(default=1)
    item_description = models.TextField()
    unit = models.CharField(max_length=50, null=True, blank=True)

    ordered_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    received_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    accepted_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    rejected_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)

    def __str__(self):
        return f'{self.grn.grn_number} - {self.item_description}'


class QCInspection(BaseModel):
    """Quality Check record linked to a GRN."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    grn = models.OneToOneField(GoodsReceiptNote, on_delete=models.CASCADE, related_name='qc_inspection')

    qc_number = models.CharField(max_length=100, unique=True)
    inspected_by = models.CharField(max_length=255, null=True, blank=True)
    inspection_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    QC_STATUS_CHOICES = [
        ('PASS', 'Pass'),
        ('PARTIAL', 'Partial'),
        ('FAIL', 'Fail'),
    ]
    status = models.CharField(max_length=10, choices=QC_STATUS_CHOICES, default='PASS')

    def save(self, *args, **kwargs):
        if not self.qc_number:
            last = QCInspection.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.qc_number = f'QC-{number:06d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.qc_number

    class Meta:
        ordering = ['-created_at']


class QCItem(BaseModel):
    """Per-item result of a QC Inspection."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    qc_inspection = models.ForeignKey(QCInspection, on_delete=models.CASCADE, related_name='items')
    grn_item = models.ForeignKey(GRNItem, on_delete=models.CASCADE, related_name='qc_results')

    accepted_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    rejected_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)

    ITEM_STATUS_CHOICES = [
        ('PASS', 'Pass'),
        ('FAIL', 'Fail'),
    ]
    item_status = models.CharField(max_length=10, choices=ITEM_STATUS_CHOICES, default='PASS')

    def __str__(self):
        return f'QCItem for {self.grn_item}'


class InventoryStock(BaseModel):
    """Running stock ledger per GRN item (one row per GRN item, updated after QC and GI)."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    grn_item = models.OneToOneField(GRNItem, on_delete=models.CASCADE, related_name='stock')

    total_accepted = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    total_issued = models.DecimalField(max_digits=15, decimal_places=3, default=0)

    @property
    def available_qty(self):
        return self.total_accepted - self.total_issued

    def __str__(self):
        return f'Stock:{self.grn_item.item_description} avail={self.available_qty}'


class GoodsIssue(BaseModel):
    """Goods Issue - deducts from InventoryStock."""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    grn_item = models.ForeignKey(GRNItem, on_delete=models.CASCADE, related_name='issues')
    stock = models.ForeignKey(InventoryStock, on_delete=models.CASCADE, related_name='issues')

    gi_number = models.CharField(max_length=100, unique=True)
    issued_qty = models.DecimalField(max_digits=15, decimal_places=3, default=0)
    issued_to = models.CharField(max_length=255, null=True, blank=True)
    issue_to_type = models.CharField(max_length=50, null=True, blank=True)
    asset_type = models.CharField(max_length=100, null=True, blank=True)
    purpose = models.TextField(null=True, blank=True)
    issued_by = models.CharField(max_length=255, null=True, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.gi_number:
            last = GoodsIssue.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.gi_number = f'GI-{number:06d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.gi_number

    class Meta:
        ordering = ['-created_at']

# ================= TECHNICIAN MASTER =================
class TechnicianMaster(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    technician_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    @property
    def name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def phone(self):
        return self.phone_number

    @property
    def type(self):
        return 'Internal'

    @property
    def availability_status(self):
        return 'Available' if self.is_active else 'Inactive'

    def save(self, *args, **kwargs):
        if not self.technician_id:
            last = TechnicianMaster.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.technician_id = f"TECH-{number:05d}"
            while TechnicianMaster.objects.filter(technician_id=self.technician_id).exists():
                number += 1
                self.technician_id = f"TECH-{number:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.technician_id} - {self.first_name} {self.last_name}"


# ================= CHECKLIST MASTER =================
class ActivityTemplate(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ChecklistMaster(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    checklist_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    activity_template = models.ForeignKey(ActivityTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    asset_category = models.ForeignKey('AssetCategory', on_delete=models.SET_NULL, null=True, blank=True, related_name='checklists')
    
    FREQUENCY_CHOICES = [
        ('Daily', 'Daily'),
        ('Weekly', 'Weekly'),
        ('Monthly', 'Monthly'),
        ('Yearly', 'Yearly'),
        ('Custom', 'Custom')
    ]
    frequency = models.CharField(max_length=50, choices=FREQUENCY_CHOICES, default='Monthly')
    custom_frequency_days = models.IntegerField(null=True, blank=True, help_text="Used when frequency is Custom")
    
    SCHEDULE_TYPE_CHOICES = [
        ('One-Time', 'One-Time'),
        ('Recurring', 'Recurring')
    ]
    schedule_type = models.CharField(max_length=50, choices=SCHEDULE_TYPE_CHOICES, default='Recurring')
    
    description = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=50, default='Active')

    def save(self, *args, **kwargs):
        if not self.checklist_id:
            last = ChecklistMaster.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.checklist_id = f"CHK-{number:05d}"
            while ChecklistMaster.objects.filter(checklist_id=self.checklist_id).exists():
                number += 1
                self.checklist_id = f"CHK-{number:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.checklist_id} - {self.name}"

class AssetChecklistMapping(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    asset = models.ForeignKey('Asset', on_delete=models.CASCADE, related_name='checklists')
    checklist = models.ForeignKey(ChecklistMaster, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.asset.asset_tag} - {self.checklist.name}"

class MaintenanceRequestChecklist(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    maintenance_request = models.ForeignKey('MaintenanceRequest', on_delete=models.CASCADE, related_name='checklists')
    checklist_master = models.ForeignKey(ChecklistMaster, on_delete=models.CASCADE)
    
    # Execution tracking
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    completed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.maintenance_request.request_number} - {self.checklist_master.name}"


class ChecklistExecution(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    checklist_execution_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='checklist_executions')
    checklist_master = models.ForeignKey(ChecklistMaster, on_delete=models.SET_NULL, null=True, blank=True, related_name='executions')
    technician = models.ForeignKey(TechnicianMaster, on_delete=models.SET_NULL, null=True, blank=True, related_name='checklist_executions')
    scheduled_date = models.DateField(null=True, blank=True)
    maintenance_date = models.DateField()
    next_maintenance_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=50, default='Medium')
    status = models.CharField(max_length=50, default='Pending')
    observations = models.TextField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    faults_identified = models.TextField(null=True, blank=True)
    recommended_actions = models.TextField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_checklist_executions')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_checklist_executions')
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.checklist_execution_id:
            last = ChecklistExecution.objects.order_by('-id').first()
            number = (last.id + 1) if last else 1
            self.checklist_execution_id = f"CHKE-{number:05d}"
            while ChecklistExecution.objects.filter(checklist_execution_id=self.checklist_execution_id).exists():
                number += 1
                self.checklist_execution_id = f"CHKE-{number:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.checklist_execution_id} | {self.asset.asset_tag}"


class ChecklistExecutionItem(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    checklist_execution = models.ForeignKey(ChecklistExecution, on_delete=models.CASCADE, related_name='items')
    checklist_item = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)
    item_remarks = models.TextField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.checklist_execution.checklist_execution_id} | {self.checklist_item}"


class ChecklistFaultHistory(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    checklist_execution = models.ForeignKey(ChecklistExecution, on_delete=models.CASCADE, related_name='fault_history')
    fault_title = models.CharField(max_length=255)
    fault_description = models.TextField(null=True, blank=True)
    breakdown_date = models.DateField(null=True, blank=True)
    resolution_action = models.TextField(null=True, blank=True)
    downtime_duration = models.CharField(max_length=100, null=True, blank=True)
    resolved_by = models.ForeignKey(TechnicianMaster, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_faults')

    def __str__(self):
        return f"{self.fault_title} | {self.checklist_execution.checklist_execution_id}"

