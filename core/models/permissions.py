from django.db import models

class Permission(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    module = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return self.name