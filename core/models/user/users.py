import uuid
from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class User(models.Model):

    USERNAME_FIELD ='email'
    REQUIRED_FIELDS = [''] 

    user_id = models.AutoField(primary_key=True)

    user_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    username = models.CharField(max_length=150)

    email = models.EmailField( max_length=191, unique=True)

    phone = models.CharField(max_length=20, null=True, blank=True)

    password_hash = models.CharField(max_length=191)

    full_name = models.CharField(max_length=191)

    employee_id = models.CharField(max_length=100, null=True, blank=True)

    designation = models.CharField(max_length=150, null=True, blank=True)

    role_id = models.IntegerField()
    

    status_id = models.IntegerField()

    reports_to = models.IntegerField(null=True, blank=True)

    permissions = models.JSONField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    last_login = models.DateTimeField(null=True, blank=True)

    password_changed_at = models.DateTimeField(null=True, blank=True)

    failed_login_attempts = models.IntegerField(default=0 )

    locked_until = models.DateTimeField(null=True, blank=True)

    profile_data = models.JSONField( null=True, blank=True)

    timezone = models.CharField(max_length=50, default="Asia/Kolkata")

    language = models.CharField(max_length=10, default="en")

    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    deleted_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_authenticated(self):
        # return True
        return self.is_active and not self.deleted_at

    @property
    def is_anonymous(self):
        return False
    
    def get_username(self):
        return self.username

    class Meta:
        db_table = "users"
        indexes = [
            models.Index(fields=["role_id"]),
            models.Index(fields=["status_id"]),
            models.Index(fields=["is_active", "deleted_at"]),
        ]

    def __str__(self):
        return self.username
    
    
