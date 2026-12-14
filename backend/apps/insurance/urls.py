from django.urls import path
from apps.insurance.views import (
    InsuranceCategoryDetailView,
    InsuranceCategoryListView,
    InsuranceProductCompareView,
    InsuranceProductDetailView,
    InsuranceProductListCreateView,
    InsuranceProductToggleActiveView,
)

urlpatterns = [
    path('categories/', InsuranceCategoryListView.as_view(), name='insurance-category-list'),
    path('categories/<str:code_or_id>/', InsuranceCategoryDetailView.as_view(), name='insurance-category-detail'),
    path('products/', InsuranceProductListCreateView.as_view(), name='insurance-product-list'),
    path('products/compare/', InsuranceProductCompareView.as_view(), name='insurance-product-compare'),
    path('products/<int:pk>/', InsuranceProductDetailView.as_view(), name='insurance-product-detail'),
    path(
        'products/<int:pk>/toggle-active/',
        InsuranceProductToggleActiveView.as_view(),
        name='insurance-product-toggle',
    ),
]
