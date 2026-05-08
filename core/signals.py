from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import Company, Tenant

@receiver(post_save, sender=Company)
def create_default_tenant(sender, instance, created, **kwargs):
    if created:
        Tenant.objects.get_or_create(
            company=instance,
            defaults={
                "name": instance.name,
                "subdomain": instance.code.lower()
            }
        )