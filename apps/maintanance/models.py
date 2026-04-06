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
#     def __str__(self):
#         return self.name


# ================= USERS / RBAC =================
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
# class Department(BaseModel):
#     tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
#     company = models.ForeignKey('Company', on_delete=models.CASCADE)

#     name = models.CharField(max_length=191)
#     code = models.CharField(max_length=50)
#     name = models.CharField(max_length=191)
#     code = models.CharField(max_length=50)

#     manager = models.ForeignKey(
#         'User',
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='managed_departments'   
#     )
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
# class User(BaseModel):
#     tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

#     email = models.EmailField(unique=True)
#     password_hash = models.CharField(max_length=191)
#     email = models.EmailField(unique=True)
#     password_hash = models.CharField(max_length=191)

#     first_name = models.CharField(max_length=100)
#     last_name = models.CharField(max_length=100)
#     first_name = models.CharField(max_length=100)
#     last_name = models.CharField(max_length=100)

#     role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
#     role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)

#     department = models.ForeignKey(
#         Department,
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='users'   
#     )
#     department = models.ForeignKey(
#         Department,
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='users'   
#     )

#     status = models.CharField(max_length=50)
#     two_factor_enabled = models.BooleanField(default=False)
#     status = models.CharField(max_length=50)
#     two_factor_enabled = models.BooleanField(default=False)

#     phone_number = models.CharField(max_length=20, null=True, blank=True)
#     avatar_url = models.URLField(null=True, blank=True)
#     phone_number = models.CharField(max_length=20, null=True, blank=True)
#     avatar_url = models.URLField(null=True, blank=True)

#     last_login_at = models.DateTimeField(null=True, blank=True)
#     last_login_at = models.DateTimeField(null=True, blank=True)


# ================= ORGANIZATION =================
# class Company(BaseModel):
#     # tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
#     name = models.CharField(max_length=191)
#     company_type = models.CharField(max_length=100)
#     code = models.CharField(max_length=50)

#     tax_id = models.CharField(max_length=100, null=True, blank=True)
#     registration_number = models.CharField(max_length=100, null=True, blank=True)
#     tax_id = models.CharField(max_length=100, null=True, blank=True)
#     registration_number = models.CharField(max_length=100, null=True, blank=True)

#     is_primary = models.BooleanField(default=False)
#     is_primary = models.BooleanField(default=False)

#     address = models.TextField()
#     phone = models.CharField(max_length=20)
#     email = models.EmailField()
#     website = models.URLField(null=True, blank=True)
#     address = models.TextField()
#     phone = models.CharField(max_length=20)
#     email = models.EmailField()
#     website = models.URLField(null=True, blank=True)


class Location(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    building_name = models.CharField(max_length=191, null=True, blank=True)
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

    depreciation_method = models.CharField(max_length=100)
    default_depreciation_rate = models.FloatField()

    useful_life_years = models.IntegerField()
    salvage_value = models.FloatField()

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

    # Tracking
    last_maintenance_date = models.DateField(null=True, blank=True)
    next_maintenance_date = models.DateField(null=True, blank=True)
    last_scan = models.DateTimeField(null=True, blank=True)

    notes = models.TextField(null=True, blank=True)

    # Installation
    installation_status = models.CharField(max_length=50, null=True, blank=True)
    installed_by = models.CharField(max_length=191, null=True, blank=True)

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


# ================= MOVEMENT =================
class AssetMovement(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)

    movement_type = models.CharField(max_length=50)

    from_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, related_name='from_loc')
    to_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, related_name='to_loc')

    from_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='from_user')
    to_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='to_user')

    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='requested_by')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='approved_by')

    request_date = models.DateTimeField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    movement_date = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=50)

    condition_before = models.CharField(max_length=50, null=True, blank=True)
    condition_after = models.CharField(max_length=50, null=True, blank=True)

    purpose = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)


class AssetRequisition(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    requisition_number = models.CharField(max_length=100, unique=True)

    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)

    category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True)
    model = models.ForeignKey(AssetModel, on_delete=models.SET_NULL, null=True)

    quantity = models.IntegerField()
    priority = models.CharField(max_length=50)

    purpose = models.TextField()
    justification = models.TextField(null=True, blank=True)

    expected_date = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=50)

    approval_info = models.JSONField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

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