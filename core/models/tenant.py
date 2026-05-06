from django.db import models



class Tenant(models.Model):
    name = models.CharField(max_length=191)
    subdomain = models.CharField(max_length=100, unique=True)
    # company = models.ForeignKey('Company', on_delete=models.CASCADE) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    company = models.ForeignKey(
        "Company",
        on_delete=models.CASCADE,
        related_name="tenants",
        null=True,    
        blank=True  
    )

    def __str__(self):
        return self.name