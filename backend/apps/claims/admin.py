from django.contrib import admin
from apps.claims.models import Claim, ClaimDocument

admin.site.register(Claim)
admin.site.register(ClaimDocument)
