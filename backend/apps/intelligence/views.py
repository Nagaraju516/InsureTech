from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.prediction.risk_assessor import assess_underwriting_risk
from ai_engine.training.evaluate_models import evaluate_local_models
from ai_engine.training.train_models import train_all_local_models
from apps.accounts.permissions import IsAdminRole
from apps.analytics.services import log_audit_event
from apps.customers.models import Customer
from apps.intelligence.models import FraudAlert, RiskAssessment
from apps.intelligence.serializers import (
    FraudAlertSerializer,
    FraudAlertUpdateSerializer,
    RiskAssessmentSerializer,
    RiskEvaluateInputSerializer,
)
from apps.intelligence.services import evaluate_and_save_risk_assessment


class EvaluateRiskView(APIView):
    """Evaluates illustrative underwriting risk locally (advisory only)."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RiskEvaluateInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        factors = {
            'smoker': data.get('smoker', False),
            'pre_existing_conditions': data.get('pre_existing_conditions', False),
            'vehicle_age_years': data.get('vehicle_age_years', 2),
            'property_age_years': data.get('property_age_years', 5),
            'fire_protection': data.get('fire_protection', True),
            'natural_disaster_zone': data.get('natural_disaster_zone', False),
            'occupation_risk': data.get('occupation_risk', 'LOW'),
            **(data.get('declared_risk_factors') or {}),
        }

        if request.user.is_authenticated and request.user.role == 'CUSTOMER':
            customer, _ = Customer.objects.get_or_create(user=request.user)
            record = evaluate_and_save_risk_assessment(
                customer=customer,
                category_code=data['category_code'],
                age=data['age'],
                coverage_amount=data['coverage_amount'],
                duration_years=data['duration_years'],
                declared_risk_factors=factors,
            )
            return Response(RiskAssessmentSerializer(record).data)

        result = assess_underwriting_risk(
            age=data['age'],
            category_code=data['category_code'],
            coverage_amount=data['coverage_amount'],
            duration_years=data['duration_years'],
            declared_risk_factors=factors,
        )
        return Response(result)


class RiskAssessmentListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RiskAssessmentSerializer

    def get_queryset(self):
        qs = RiskAssessment.objects.select_related('customer__user', 'policy')
        if getattr(self.request.user, 'is_admin_role', False):
            cat = self.request.query_params.get('category', '').strip().upper()
            if cat:
                qs = qs.filter(category_code=cat)
            return qs
        customer = getattr(self.request.user, 'customer_profile', None)
        return qs.filter(customer=customer) if customer else RiskAssessment.objects.none()


class FraudAlertListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    serializer_class = FraudAlertSerializer

    def get_queryset(self):
        qs = FraudAlert.objects.select_related('claim__customer__user', 'claim__policy')
        severity = self.request.query_params.get('severity', '').strip().upper()
        if severity:
            qs = qs.filter(severity=severity)
        status_filter = self.request.query_params.get('status', '').strip().upper()
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class FraudAlertResolveView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def patch(self, request, pk):
        alert = FraudAlert.objects.select_related('claim').filter(pk=pk).first()
        if not alert:
            return Response({'detail': 'Fraud alert not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = FraudAlertUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        alert.status = serializer.validated_data['status']
        alert.resolution_notes = serializer.validated_data.get('resolution_notes', '')
        alert.reviewed_by = request.user
        alert.save()

        log_audit_event(
            actor=request.user,
            action='ADMIN_FRAUD_ALERT_UPDATED',
            entity_type='FraudAlert',
            entity_id=alert.id,
            details={'claim_reference': alert.claim.claim_reference, 'status': alert.status},
            request=request,
        )
        return Response(FraudAlertSerializer(alert).data)


class RetrainLocalModelsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request):
        versions = train_all_local_models()
        metrics = evaluate_local_models()
        log_audit_event(
            actor=request.user,
            action='AI_MODELS_RETRAINED',
            entity_type='AIEngine',
            entity_id='local',
            details={'versions': versions, 'metrics': metrics},
            request=request,
        )
        return Response({'detail': 'Local AI/ML models trained and evaluated successfully.', 'models': versions, 'metrics': metrics})


class LocalModelMetricsView(APIView):
    """Returns holdout evaluation metrics (MAE, RMSE, R2, Precision, Recall, F1) for local AI models."""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        return Response(evaluate_local_models())


class RiskWhatIfSimulatorView(APIView):
    """Compares baseline underwriting risk against risk-mitigated scenarios locally."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RiskEvaluateInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        baseline_factors = {
            'smoker': data.get('smoker', False),
            'pre_existing_conditions': data.get('pre_existing_conditions', False),
            'vehicle_age_years': data.get('vehicle_age_years', 2),
            'property_age_years': data.get('property_age_years', 5),
            'fire_protection': data.get('fire_protection', True),
            'natural_disaster_zone': data.get('natural_disaster_zone', False),
            'occupation_risk': data.get('occupation_risk', 'LOW'),
            **(data.get('declared_risk_factors') or {}),
        }
        baseline = assess_underwriting_risk(
            age=data['age'],
            category_code=data['category_code'],
            coverage_amount=data['coverage_amount'],
            duration_years=data['duration_years'],
            declared_risk_factors=baseline_factors,
        )

        mitigated_factors = {
            **baseline_factors,
            'smoker': False,
            'fire_protection': True,
            'natural_disaster_zone': False,
            'occupation_risk': 'LOW',
            'vehicle_age_years': min(int(baseline_factors.get('vehicle_age_years', 2)), 2),
        }
        mitigated = assess_underwriting_risk(
            age=data['age'],
            category_code=data['category_code'],
            coverage_amount=data['coverage_amount'],
            duration_years=data['duration_years'],
            declared_risk_factors=mitigated_factors,
        )
        delta = round(baseline['risk_score'] - mitigated['risk_score'], 2)
        return Response(
            {
                'baseline': baseline,
                'mitigated': mitigated,
                'risk_score_reduction': delta,
                'is_advisory': True,
            }
        )
