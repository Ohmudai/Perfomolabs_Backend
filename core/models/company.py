from django.db import models

def company_logo_path(instance, filename):
    return f'company/{instance.code}/logo/{filename}'

def company_favicon_path(instance, filename):
    return f'company/{instance.code}/favicon/{filename}'


class Company(models.Model):
    # tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    name = models.CharField(max_length=191)
    company_type = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)

    tax_id = models.CharField(max_length=100, null=True, blank=True)
    gst_no = models.CharField(max_length=100, null=True, blank=True)
    hsn_code = models.CharField(max_length=100, null=True, blank=True)
    # registration_number = models.CharField(max_length=100, null=True, blank=True)

    is_primary = models.BooleanField(default=False)

    address = models.TextField()
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    pin_code = models.CharField(max_length=100, null=True, blank=True)
    
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(null=True, blank=True)

    logo = models.ImageField(upload_to=company_logo_path, null=True, blank=True)
    favicon = models.ImageField(upload_to=company_favicon_path, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name