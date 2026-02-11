from django.db import models




class AdminRoleMaster(models.Model):
    """
    Master table for defining administrator roles.
    This table has NO dependencies and is used as a reference
    by admin_users and other admin-related modules.
    """

    role_id = models.AutoField(primary_key=True)
    role_code = models.CharField(max_length=50, unique=True)
    role_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    permissions = models.JSONField(null=True, blank=True)
    is_system_role = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)
    level = models.IntegerField(default=0) 
    created_by = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = 'admin_role_master'
        ordering = ["-level"]

    def __str__(self):
        return f"{self.role_name} ({self.role_code})"
