from django.contrib import admin
from .models.Common import CompanyMas, ColorMas, SizeMas, SizeGroupMas, PartyMas, CurrencyMas, UomMas, HsnMas

admin.site.register(CompanyMas)
admin.site.register(ColorMas)
admin.site.register(SizeMas)
admin.site.register(SizeGroupMas)
admin.site.register(PartyMas)
admin.site.register(CurrencyMas)
admin.site.register(UomMas)
admin.site.register(HsnMas)

# Register your models here.
