from django.urls import path
from apps.analytics.views import (
    AdminAnalyticsTrendsView,
    AdminAuditLogListView,
    AdminDashboardAnalyticsView,
    AdminRatingModerateView,
    AdminReportExportView,
    PlatformRatingListCreateView,
)

urlpatterns = [
    path('dashboard/', AdminDashboardAnalyticsView.as_view(), name='admin-dashboard-analytics'),
    path('admin/dashboard/', AdminDashboardAnalyticsView.as_view(), name='admin-dashboard-analytics-alt'),
    path('trends/', AdminAnalyticsTrendsView.as_view(), name='admin-analytics-trends'),
    path('reports/', AdminReportExportView.as_view(), name='admin-reports'),
    path('admin/reports/', AdminReportExportView.as_view(), name='admin-reports-alt'),
    path('audit-logs/', AdminAuditLogListView.as_view(), name='admin-audit-logs'),
    path('admin/audit-logs/', AdminAuditLogListView.as_view(), name='admin-audit-logs-alt'),
    path('ratings/', PlatformRatingListCreateView.as_view(), name='ratings-summary'),
    path('ratings/submit/', PlatformRatingListCreateView.as_view(), name='ratings-submit'),
    path('ratings/<int:pk>/moderate/', AdminRatingModerateView.as_view(), name='ratings-moderate'),
]
