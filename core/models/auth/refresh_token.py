import uuid
from django.db import models
from django.utils import timezone


class AuthRefreshToken(models.Model):
    id = models.BigAutoField(primary_key=True)

    token_hash = models.CharField(
        max_length=64,
        unique=True
    )

    user_type = models.CharField(
        max_length=10,
        choices=(("admin", "Admin"), ("user", "User"))
    )

    user_id = models.BigIntegerField()

    device_id = models.UUIDField(default=uuid.uuid4)

    user_agent = models.TextField(null=True, blank=True)

    expires_at = models.DateTimeField()

    is_revoked = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "auth_refresh_tokens"
        indexes = [
            models.Index(fields=["user_type", "user_id"]),
            models.Index(fields=["token_hash"]),
        ]

    def is_expired(self):
        return timezone.now() >= self.expires_at