import uuid
from django.db import models


class UserSession(models.Model):
    """
    Stores active login sessions.
    Used for authentication and session tracking.
    """

    session_id = models.AutoField(primary_key=True)

    session_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    user_id = models.IntegerField()

    session_token = models.CharField(max_length=255, unique=True)

    ip_address = models.GenericIPAddressField(null=True, blank=True)

    user_agent = models.TextField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    expires_at = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)



    class Meta:
        db_table = "user_sessions"
        indexes = [
            models.Index(fields=["user_id"]),
            models.Index(fields=["session_token"]),
            models.Index(fields=["expires_at"]),
        ]

    def __str__(self):
        return f"Session for user {self.user_id}"
