from django.db import models


class CompanyMas(models.Model):
    name = models.CharField(max_length=60, unique=True)
    phone_no = models.CharField(max_length=191)
    address1 = models.CharField(max_length=191)
    address2 = models.CharField(max_length=191)
    city = models.CharField(max_length=191)
    state = models.CharField(max_length=191)
    country = models.CharField(max_length=191)
    pan_no = models.CharField(max_length=191, unique=False, blank=True, null=True)
    gst_in = models.CharField(max_length=191, unique=False)
    status = models.BooleanField()
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    created_by = models.CharField(max_length=191)
    updated_by = models.CharField(max_length=191)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "company_mas"
        indexes = [
            models.Index(fields=["status"], name="idx_status"),
        ]

    def __str__(self):
        return self.name 