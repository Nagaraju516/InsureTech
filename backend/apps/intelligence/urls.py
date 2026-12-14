from django.urls import path
from apps.intelligence.views import (
    EvaluateRiskView,
    FraudAlertListView,
    FraudAlertResolveView,
    RetrainLocalModelsView,
    RiskAssessmentListView,
)

urlpatterns = [
    path('risk/evaluate/', EvaluateRiskView.as_view(), name='risk-evaluate'),
oj    path('risk-assessments/', RiskAssessmentListView.as_view(), name='risk-assessment-list'),
    path('risk-assessments/evaluate/', EvaluateRiskView.as_view(), name='risk-assessment-evaluate'),
    path('fraud-alerts/', FraudAlertListView.as_view(), name='fraud-alert-list'),
    path('fraud-alerts/<int:pk>/', FraudAlertResolveView.as_view(), name='fraud-alert-detail'),
    path('retrain/', RetrainLocalModelsView.as_view(), name='ai-retrain'),
    path('models/retrain/', RetrainLocalModelsView.as_view(), name='ai-models-retrain'),
]
