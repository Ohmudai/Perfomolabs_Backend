import uuid
from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class User(models.Model):

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    user_id = models.AutoField(primary_key=True)
    user_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    # 🔹 Basic Info
    email = models.EmailField(max_length=191, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    # 🔹 Relationships (centralized in core)
    tenant = models.ForeignKey("core.Tenant", on_delete=models.CASCADE)

    role = models.ForeignKey("core.Role", on_delete=models.SET_NULL, null=True)

    department = models.ForeignKey(
        "core.Department",
        on_delete=models.SET_NULL,
        null=True,
        related_name="users"
    )

    # 🔹 Contact
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    avatar_url = models.URLField(null=True, blank=True)

    # 🔹 Employee Info (KEPT from old core)
    employee_id = models.CharField(max_length=100, null=True, blank=True)
    designation = models.CharField(max_length=150, null=True, blank=True)
    reports_to = models.IntegerField(null=True, blank=True)

    # 🔹 Auth & Security
    password_hash = models.CharField(max_length=191)
    two_factor_enabled = models.BooleanField(default=False)
    permissions = models.JSONField(null=True, blank=True)

    # 🔹 Status
    status = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    # 🔹 Tracking
    last_login_at = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    # 🔹 Metadata
    profile_data = models.JSONField(null=True, blank=True)
    timezone = models.CharField(max_length=50, default="Asia/Kolkata")
    language = models.CharField(max_length=10, default="en")

    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_authenticated(self):
        return self.is_active and not self.deleted_at

    @property
    def is_anonymous(self):
        return False

    def get_username(self):
        return self.email

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        db_table = "users"
        indexes = [
            models.Index(fields=["is_active", "deleted_at"]),
        ]