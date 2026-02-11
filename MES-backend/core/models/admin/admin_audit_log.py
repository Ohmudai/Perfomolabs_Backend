import uuid
from django.db import models


class AdminAuditLog(models.Model):
    """
    Tracks actions performed by admin users.
    Designed for security auditing and compliance.
    Foreign keys are intentionally deferred.
    """

    log_id = models.AutoField(primary_key=True)

    log_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False )

    admin_user_id = models.IntegerField()

    entity_type = models.CharField(max_length=100)

    entity_id = models.IntegerField( null=True, blank=True)

    action = models.CharField(max_length=50)

    ip_address = models.GenericIPAddressField(null=True, blank=True)

    user_agent = models.TextField(null=True, blank=True)

    old_values = models.JSONField(null=True, blank=True )

    new_values = models.JSONField(null=True, blank=True)

    changed_fields = models.JSONField(null=True, blank=True)

    request_url = models.TextField(null=True, blank=True)

    request_method = models.CharField(max_length=10, null=True, blank=True)

    request_params = models.JSONField(null=True, blank=True)

    status_code = models.IntegerField(null=True, blank=True)

    error_message = models.TextField(null=True, blank=True)

    performed_at = models.DateTimeField(auto_now_add=True)

    factory_id = models.IntegerField(null=True, blank=True)

    

    class Meta:
        db_table = "admin_audit_log"
        indexes = [
            models.Index(fields=["admin_user_id", "performed_at"]),
            models.Index(fields=["entity_type", "entity_id"]),
            models.Index(fields=["action", "performed_at"]),
        ]

    def __str__(self):
        return f"{self.action} by admin {self.admin_user_id}"
