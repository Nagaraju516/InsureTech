from django.urls import path
from apps.premiums.views import (
    CalculatePremiumView,
    ComparePremiumTiersView,
    MyPremiumCalculationsView,
    PremiumConfigView,
)

urlpatterns = [
    path('config/', PremiumConfigView.as_view(), name='premium-config'),
    path('calculate/', CalculatePremiumView.as_view(), name='premium-calculate'),
    path('compare-tiers/', ComparePremiumTiersView.as_view(), name='premium-compare-tiers'),
    path('history/', MyPremiumCalculationsView.as_view(), name='premium-history'),
]
