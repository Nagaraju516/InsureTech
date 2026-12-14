from django.conf import settings
from django.db import models
from apps.claims.models import Claim
from apps.customers.models import Customer
from apps.policies.models import Policy


class RiskAssessment(models.Model):
ect    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='risk_assessments',
    )
    policy = models.ForeignKey(
        Policy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='risk_assessments',
    )
    category_code = models.CharField(max_length=30)
    risk_score = models.DecimalField(max_digits=5, decimal_places=2)
    risk_category = models.CharField(max_length=30)
    contributing_factors = models.JSONField(default=list)
    explanation = models.TextField()
    model_version = models.CharField(max_length=40, default='insuretech-risk-v1.0-local')
    is_advisory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'risk_assessments'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Risk {self.risk_score} ({self.risk_category}) - {self.category_code}"


class FraudAlert(models.Model):
    class Severity(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        ACKNOWLEDGED = 'ACKNOWLEDGED', 'Acknowledged'
        DISMISSED = 'DISMISSED', 'Dismissed'
        ESCALATED = 'ESCALATED', 'Escalated'

    claim = models.ForeignKey(
        Claim,
        on_delete=models.CASCADE,
        related_name='fraud_alerts',
    )
    fraud_score = models.DecimalField(max_digits=5, decimal_places=2)
    severity = models.CharField(max_length=20, choices=Severity.choices)
    suspicious_indicators = models.JSONField(default=list)
    explanation = models.TextField()
    review_recommendation = models.TextField()
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_fraud_alerts',
    )
    resolution_notes = models.TextField(blank=True, default='')
    is_advisory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'fraud_alerts'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"FraudAlert {self.severity} ({self.fraud_score}) - {self.claim.claim_reference}"
