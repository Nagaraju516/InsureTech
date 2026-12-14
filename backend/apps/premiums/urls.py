from django.urls import path
from apps.premiums.views import CalculatePremiumView, MyPremiumCalculationsView

urlpatterns = [
    path('calculate/', CalculatePremiumView.as_view(), name='premium-calculate'),
    path('history/', MyPremiumCalculationsView.as_view(), name='premium-history'),
]
