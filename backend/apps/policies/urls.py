from django.urls import path
from apps.policies.views import (
    AdminPolicyDetailUpdateView,
    AdminPolicyExportCsvView,
    AdminPolicyListView,
    AdminRenewalExpirySweepView,
    MyPolicyListView,
    PolicyCancelView,
    PolicyCertificatePdfView,
    PolicyDetailView,
    PolicyListView,
    PolicyPurchaseView,
    PolicyRenewView,
)

urlpatterns = [
    path('', PolicyListView.as_view(), name='policy-list'),
    path('my/', MyPolicyListView.as_view(), name='policy-my-list'),
    path('purchase/', PolicyPurchaseView.as_view(), name='policy-purchase'),
    path('<int:pk>/', PolicyDetailView.as_view(), name='policy-detail'),
    path('<int:pk>/certificate/', PolicyCertificatePdfView.as_view(), name='policy-certificate-pdf'),
    path('<int:pk>/cancel/', PolicyCancelView.as_view(), name='policy-cancel'),
    path('<int:pk>/renew/', PolicyRenewView.as_view(), name='policy-renew'),
    path('<int:pk>/status/', AdminPolicyDetailUpdateView.as_view(), name='policy-admin-status'),
    path('admin/', AdminPolicyListView.as_view(), name='admin-policy-list'),
    path('admin/export-csv/', AdminPolicyExportCsvView.as_view(), name='admin-policy-export-csv'),
    path('admin/check-renewals/', AdminRenewalExpirySweepView.as_view(), name='admin-policy-check-renewals'),
    path('admin/<int:pk>/', AdminPolicyDetailUpdateView.as_view(), name='admin-policy-detail'),
]
