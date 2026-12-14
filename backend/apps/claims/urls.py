from django.urls import path
from apps.claims.views import (
    AdminClaimListView,
    AdminClaimReviewView,
    ClaimDetailView,
    ClaimDocumentDownloadView,
    ClaimDocumentUploadView,
    ClaimListView,
    ClaimSubmitView,
    ClaimTimelineView,
    ClaimWithdrawView,
    MyClaimListView,
)

urlpatterns = [
    path('', ClaimListView.as_view(), name='claim-list'),
    path('my/', MyClaimListView.as_view(), name='claim-my-list'),
    path('submit/', ClaimSubmitView.as_view(), name='claim-submit'),
    path('<int:pk>/', ClaimDetailView.as_view(), name='claim-detail'),
    path('<int:pk>/timeline/', ClaimTimelineView.as_view(), name='claim-timeline'),
    path('<int:pk>/withdraw/', ClaimWithdrawView.as_view(), name='claim-withdraw'),
    path('<int:pk>/documents/', ClaimDocumentUploadView.as_view(), name='claim-document-upload'),
    path('<int:pk>/review/', AdminClaimReviewView.as_view(), name='claim-review'),
    path('documents/<int:doc_id>/download/', ClaimDocumentDownloadView.as_view(), name='claim-document-download'),
    path('admin/', AdminClaimListView.as_view(), name='admin-claim-list'),
    path('admin/<int:pk>/review/', AdminClaimReviewView.as_view(), name='admin-claim-review'),
]
