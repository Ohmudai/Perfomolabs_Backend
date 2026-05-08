import uuid
from django.db import models
from django.contrib.auth.hashers import make_password, check_password

import uuid
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
# from core.models import Tenant, Company, Role, Department

class User(models.Model):

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = [] 

    user_id = models.AutoField(primary_key=True)
    user_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    username = models.CharField(max_length=150,unique=True)
    email = models.EmailField(max_length=191, unique=False)
    # phone = models.CharField(max_length=20, null=True, blank=True)
    password_hash = models.CharField(max_length=191)
    # full_name = models.CharField(max_length=191)
    
    # New name fields
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    
    employee_id = models.CharField(max_length=100, null=True, blank=True)
    designation = models.CharField(max_length=150, null=True, blank=True)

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
        ]

    def __str__(self):
        return self.username or self.email
    
    
