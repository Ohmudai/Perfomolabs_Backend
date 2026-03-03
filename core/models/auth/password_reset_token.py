import uuid
from django.db import models


class PasswordResetToken(models.Model):
    """
    Stores password reset tokens for admin and users.
    Used for secure password reset workflows.
    """

    token_id = models.AutoField(primary_key=True)

    token_uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    
    user_id = models.IntegerField()

    token = models.CharField(max_length=191, unique=True)
    email = models.EmailField(max_length=255, null=True)

    user_type = models.CharField(max_length=50,null=True)   
    is_used = models.BooleanField(default=False)

    expires_at = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)



    class Meta:
        db_table = "password_reset_tokens"
        indexes = [
            models.Index(fields=["user_id"]),
            models.Index(fields=["token"]),
            models.Index(fields=["expires_at"]),
        ]

    def __str__(self):
        return f"Password reset token for user {self.user_id}"
