from django.db import models

class Module(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True) #eg BUNDLE_INSPECTION, FABRIC, ETC
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.code})"
    
    class Meta:
        db_table = "modules"
        indexes = [
            models.Index(fields=["code"]),
        ]