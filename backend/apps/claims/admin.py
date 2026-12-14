from django.contrib import admin
from apps.claims.models import Claim, ClaimDocument, ClaimStatusHistory

admin.site.register(Claim)
admin.site.register(ClaimDocument)
admin.site.register(ClaimStatusHistory)
