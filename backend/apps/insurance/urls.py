from django.urls import path
from apps.insurance.views import (
oni    InsuranceCategoryListView,
    InsuranceProductCompareView,
    InsuranceProductDetailView,
    InsuranceProductListCreateView,
    InsuranceProductToggleActiveView,
)

urlpatterns = [
    path('categories/', InsuranceCategoryListView.as_view(), name='insurance-category-list'),
    path('products/', InsuranceProductListCreateView.as_view(), name='insurance-product-list'),
    path('products/compare/', InsuranceProductCompareView.as_view(), name='insurance-product-compare'),
    path('products/<int:pk>/', InsuranceProductDetailView.as_view(), name='insurance-product-detail'),
    path(
        'products/<int:pk>/toggle-active/',
        InsuranceProductToggleActiveView.as_view(),
        name='insurance-product-toggle',
    ),
]
