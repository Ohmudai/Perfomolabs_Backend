import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin


class AdminUser(models.Model):
    """
    Stores administrator accounts.
    Foreign keys are intentionally deferred.
    """

    admin_user_id = models.AutoField(primary_key=True)

    admin_uid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(max_length=191, unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    password_hash = models.CharField(max_length=191)
    full_name = models.CharField(max_length=191)
    profile_image_url = models.URLField(null=True, blank=True)
    role_id = models.IntegerField()
    created_by = models.IntegerField(null=True, blank=True)
    permissions = models.JSONField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_super_admin = models.BooleanField(default=False)
    last_login = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)
    timezone = models.CharField(max_length=50, default="Asia/Kolkata")
    language = models.CharField(max_length=10, default="en")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = "admin_users"

    def __str__(self):
        return self.username
