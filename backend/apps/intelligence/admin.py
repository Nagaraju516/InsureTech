from django.contrib import admin
from apps.intelligence.models import FraudAlert, RiskAssessment

admin.site.register(RiskAssessment)
admin.site.register(FraudAlert)
