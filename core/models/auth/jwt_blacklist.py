from django.db import models


class JWTBlacklist(models.Model):
    token = models.CharField(
        max_length=255,
        unique=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = "jwt_blacklist"

    def __str__(self):
        return "Blacklisted JWT"