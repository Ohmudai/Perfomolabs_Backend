from django.contrib import admin

# Register your models here.
from .models import *
from core.models import (Tenant, Role, Company, Department, Permission)
from core.models.user.users import ( User )

admin.site.register(Tenant)
admin.site.register(User)
admin.site.register(Role)
admin.site.register(Permission)
admin.site.register(Asset)
admin.site.register(AssetMovement)
admin.site.register(Company)
admin.site.register(Department)
admin.site.register(Location)
admin.site.register(Vendor)
admin.site.register(AssetCategory)
admin.site.register(AssetModel)
admin.site.register(AssetDocument)
admin.site.register(NumberSequence)
admin.site.register(Notification)

