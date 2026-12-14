from django.contrib import admin
from apps.policies.models import Policy, PolicyHolder


@admin.register(PolicyHolder)
class PolicyHolderAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'customer', 'relationship', 'vehicle_registration')


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = ('policy_number', 'customer', 'product', 'status', 'coverage_amount', 'end_date')
    list_filter = ('status', 'product__category')
