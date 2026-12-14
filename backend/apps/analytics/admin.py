from django.contrib import admin
from apps.analytics.models import AuditLog, PlatformRating

admin.site.register(AuditLog)
admin.site.register(PlatformRating)
