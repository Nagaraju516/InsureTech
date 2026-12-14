from django.contrib import admin
from apps.insurance.models import InsuranceCategory, InsuranceProduct

admin.site.register(InsuranceCategory)
admin.site.register(InsuranceProduct)
