from django.db import models
from core.models.company import Company
from core.models.admin.admin_users import AdminUser


class TermsAndCondition(models.Model):

    TERMS_TYPE_CHOICES = (
        ('GLOBAL', 'GLOBAL'),
        ('COMPANY', 'COMPANY'),
    )

    id = models.AutoField(primary_key=True)

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='terms_and_conditions',
        null=True,
        blank=True
    )

    terms_type = models.CharField(
        max_length=20,
        choices=TERMS_TYPE_CHOICES,
        default='GLOBAL'
    )

    title = models.CharField(max_length=255)

    content = models.TextField()

    version = models.PositiveIntegerField(default=1)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    created_by = models.ForeignKey(
        AdminUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='terms_conditions_created'
    )

    updated_at = models.DateTimeField(blank=True, null=True)

    updated_by = models.ForeignKey(
        AdminUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='terms_conditions_updated'
    )
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "terms_and_conditions"

    def __str__(self):
        return f"{self.title} ({self.terms_type})"
