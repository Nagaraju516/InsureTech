from django.urls import path
from apps.payments.views import (
    AdminPaymentListView,
    MyPaymentListView,
    PaymentListView,
    PaymentReceiptDetailView,
    SimulatePaymentView,
)

urlpatterns = [
    path('', PaymentListView.as_view(), name='payment-list'),
    path('simulate/', SimulatePaymentView.as_view(), name='payment-simulate'),
    path('my/', MyPaymentListView.as_view(), name='payment-my-list'),
    path('<int:pk>/receipt/', PaymentReceiptDetailView.as_view(), name='payment-receipt'),
    path('admin/', AdminPaymentListView.as_view(), name='admin-payment-list'),
]
