from django.db import models


class UserRoleMaster(models.Model):
    """
    Master table for factory/client user roles.
    Factory dependency is intentionally deferred.
    """

    role_id = models.AutoField(primary_key=True)

    role_code = models.CharField(max_length=50, unique=True)

    role_name = models.CharField(max_length=100)

    description = models.TextField(null=True, blank=True)

    module_permissions = models.JSONField(null=True, blank=True)

    feature_permissions = models.JSONField(null=True, blank=True)

    is_system_role = models.BooleanField(default=False)

    is_default = models.BooleanField(default=False)

    hierarchy_level = models.IntegerField(default=0)

    data_scopes = models.JSONField(null=True, blank=True)

    created_by = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    

    class Meta:
        db_table = "user_role_master"
        ordering = ["-hierarchy_level"]

    def __str__(self):
        return f"{self.role_name} ({self.role_code})"
