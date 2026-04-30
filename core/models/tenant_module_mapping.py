from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db.models import Q
from core.models.tenant import Tenant
from core.models.module import Module


class ModuleMapperQuerySet(models.QuerySet):
    def active(self):
        today = timezone.now().date()
        return self.filter(
            is_enabled=True, module__is_active=True  , module__deleted_at__isnull=True 
        ).filter(
            Q(start_date__isnull=True) | Q(start_date__lte=today),
            Q(end_date__isnull=True) | Q(end_date__gte=today),
        )


class ModuleMapper(models.Model):
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="module_mappings"
    )
    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name="tenant_mappings"
    )

    is_enabled = models.BooleanField(default=True)

    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ModuleMapperQuerySet.as_manager()

    class Meta:
        db_table = "module_mapper"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "module"],
                name="unique_tenant_module"
            )
        ]
        indexes = [
            models.Index(fields=["tenant"]),
            models.Index(fields=["module"]),
            models.Index(fields=["tenant", "module"]), 
        ]

    def clean(self):
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValidationError("start_date cannot be after end_date")
    def save(self, *args, **kwargs):
        self.full_clean() 
        super().save(*args, **kwargs)

    def is_active(self):
        today = timezone.now().date()

        if not self.is_enabled:
            return False
        
        if not self.module.is_active or self.module.deleted_at is not None:
            return False

        if self.start_date and self.start_date > today:
            return False

        if self.end_date and self.end_date < today:
            return False

        return True

    def __str__(self):
        status = "Enabled" if self.is_enabled else "Disabled"
        return f"{self.tenant} - {self.module} ({status})"