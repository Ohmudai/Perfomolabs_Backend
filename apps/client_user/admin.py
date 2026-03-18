from django.contrib import admin
from .models.Common import CompanyMas, ColorMas, SizeMas, SizeGroupMas, PartyMas, CurrencyMas

admin.site.register(CompanyMas)
admin.site.register(ColorMas)
admin.site.register(SizeMas)
admin.site.register(SizeGroupMas)
admin.site.register(PartyMas)
admin.site.register(CurrencyMas)

# Register your models here.
