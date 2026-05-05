import uuid
import random
import string
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class User(models.Model):

    MAINTENANCE_ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('GM', 'GM'),
        ('Maintenance Manager', 'Maintenance Manager'),
        ('Staff User', 'Staff User'),
        ('New User', 'New User'),
    ]

    MAINTENANCE_PERMISSION_CHOICES = [
        ('View', 'View'),
        ('Create', 'Create'),
        ('Edit', 'Edit'),
    ]

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = [] 

    user_id = models.AutoField(primary_key=True)
    user_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    username = models.CharField(max_length=150)
    email = models.EmailField(max_length=191, unique=True)
    # phone = models.CharField(max_length=20, null=True, blank=True)
    password_hash = models.CharField(max_length=191)
    # full_name = models.CharField(max_length=191)
    
    # New name fields
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    
    employee_id = models.CharField(max_length=100, null=True, blank=True)
    employee_code = models.CharField(max_length=50, unique=True, null=True, blank=True, db_index=True)
    designation = models.CharField(max_length=150, null=True, blank=True)
    maintenance_role = models.CharField(
        max_length=30,
        choices=MAINTENANCE_ROLE_CHOICES,
        default='New User',
        null=True,
        blank=True
    )
    maintenance_permission = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text="List of granted permissions: View, Create, Edit"
    )
    location = models.ForeignKey(
        'maintanance.Location',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users'
    )

    # Foreign keys to new tables
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
    company = models.ForeignKey('core.Company', on_delete=models.CASCADE, null=True, blank=True)
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    role = models.ForeignKey('core.Role', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
        
    # Keeping original role_id and status_id for backward compatibility
    # role_id = models.IntegerField(null=True, blank=True)
    status_id = models.IntegerField(null=True, blank=True)
    
    reports_to = models.IntegerField(null=True, blank=True)
    # permissions = models.JSONField(null=True, blank=True)
    permissions = models.ManyToManyField('core.Permission', blank=True, related_name='users')
    extra_permissions = models.JSONField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    # last_login = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    profile_data = models.JSONField(null=True, blank=True)
    timezone = models.CharField(max_length=50, default="Asia/Kolkata")
    language = models.CharField(max_length=10, default="en")
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    # Additional fields
    two_factor_enabled = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    avatar_url = models.URLField(null=True, blank=True)
    last_login_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_authenticated(self):
        return self.is_active and not self.deleted_at

    @property
    def is_anonymous(self):
        return False
    
    def get_username(self):
        return self.username
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username  # fallback

    class Meta:
        db_table = "users"
        indexes = [
            # models.Index(fields=["role_id"]),
            models.Index(fields=["status_id"]),
            models.Index(fields=["is_active", "deleted_at"]),
            models.Index(fields=["tenant"]),
            models.Index(fields=["company"]),
            models.Index(fields=["department"]),
            models.Index(fields=["role"]),
            models.Index(fields=["email"]),
            models.Index(fields=["user_uid"]),
            models.Index(fields=["employee_code"]),
        ]

    def __str__(self):
        return self.username or self.email

    @staticmethod
    def generate_employee_code(username):
        """Generate unique employee code: <USERNAME_PREFIX><5_DIGIT_UNIQUE_CODE>"""
        prefix = (username or 'USER').strip().upper().replace(' ', '')
        # Limit prefix length to keep code reasonable
        if len(prefix) > 10:
            prefix = prefix[:10]

        for _ in range(100):  # Retry up to 100 times to avoid infinite loop
            digits = ''.join(random.choices(string.digits, k=5))
            code = f"{prefix}{digits}"
            if not User.objects.filter(employee_code=code).exists():
                return code

        raise ValueError('Unable to generate unique employee code after 100 attempts')
    
    
