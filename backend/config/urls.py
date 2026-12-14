"""Root URL configuration for InsureTech backend."""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='api-schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='api-schema'), name='api-docs'),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/customers/', include('apps.customers.urls')),
    path('api/insurance/', include('apps.insurance.urls')),
    path('api/policies/', include('apps.policies.urls')),
    path('api/premiums/', include('apps.premiums.urls')),
    path('api/payments/', include('apps.payments.urls')),
    path('api/claims/', include('apps.claims.urls')),
    path('api/intelligence/', include('apps.intelligence.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
]
