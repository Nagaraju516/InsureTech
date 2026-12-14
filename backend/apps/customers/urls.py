from django.urls import path
from apps.customers.views import (
    AdminCustomerDetailView,
    AdminCustomerListView,
    CustomerDashboardView,
    CustomerMeProfileView,
)

urlpatterns = [
    path('me/', CustomerMeProfileView.as_view(), name='customer-me'),
    path('dashboard/', CustomerDashboardView.as_view(), name='customer-dashboard'),
    path('', AdminCustomerListView.as_view(), name='admin-customer-list'),
    path('<int:pk>/', AdminCustomerDetailView.as_view(), name='admin-customer-detail'),
]
