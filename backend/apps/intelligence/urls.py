from django.urls import path
from apps.intelligence.views import (
    EvaluateRiskView,
    FraudAlertListView,
    FraudAlertResolveView,
    FraudRulesCatalogView,
    LocalModelMetricsView,
    RetrainLocalModelsView,
    RiskAssessmentListView,
    RiskWhatIfSimulatorView,
)

urlpatterns = [
    path('risk/evaluate/', EvaluateRiskView.as_view(), name='risk-evaluate'),
    path('risk/what-if/', RiskWhatIfSimulatorView.as_view(), name='risk-what-if'),
    path('risk-assessments/', RiskAssessmentListView.as_view(), name='risk-assessment-list'),
    path('risk-assessments/evaluate/', EvaluateRiskView.as_view(), name='risk-assessment-evaluate'),
    path('fraud-alerts/', FraudAlertListView.as_view(), name='fraud-alert-list'),
    path('fraud-alerts/<int:pk>/', FraudAlertResolveView.as_view(), name='fraud-alert-detail'),
    path('fraud-rules/', FraudRulesCatalogView.as_view(), name='fraud-rules-catalog'),
    path('retrain/', RetrainLocalModelsView.as_view(), name='ai-retrain'),
    path('models/retrain/', RetrainLocalModelsView.as_view(), name='ai-models-retrain'),
    path('models/metrics/', LocalModelMetricsView.as_view(), name='ai-models-metrics'),
]
