from django.db import models

class CurrencyMas(models.Model):

    name = models.CharField(max_length=191)

    status = models.BooleanField(default=True)

    # store financial year conversion rates
    fin_year_rates = models.JSONField(default=list, blank=True, null=True)

    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)

    tenant = models.ForeignKey(
        'core.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'currency_mas'
        indexes = [
            models.Index(
                fields=['status'],
                name='idx_currency_status'
            ),
        ]

    def __str__(self):
        return self.name