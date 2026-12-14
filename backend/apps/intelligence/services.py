from datetime import timedelta
from decimal import Decimal
from django.utils import timezone

from ai_engine.fraud_detection.fraud_detector import evaluate_claim_fraud
from ai_engine.prediction.risk_assessor import assess_underwriting_risk
from apps.claims.models import Claim
from apps.intelligence.models import FraudAlert, RiskAssessment
from apps.notifications.services import notify_admins


def run_and_store_risk_assessment(
    *,
    customer,
    policy=None,
    category_code: str,
    age: int,
    coverage_amount: float,
    duration_years: int,
    declared_risk_factors: dict | None = None,
) -> RiskAssessment:
    result = assess_underwriting_risk(
        age=age,
        category_code=category_code,
        coverage_amount=coverage_amount,
        duration_years=duration_years,
        declared_risk_factors=declared_risk_factors,
    )
    return RiskAssessment.objects.create(
        customer=customer,
        policy=policy,
        category_code=category_code.upper(),
        risk_score=Decimal(str(result['risk_score'])),
        risk_category=result['risk_category'],
        contributing_factors=result['contributing_factors'],
        explanation=result['explanation'],
        model_version=result['model_version'],
        is_advisory=True,
    )


def evaluate_and_store_fraud_alert(claim: Claim) -> FraudAlert:
    """
    Evaluate claim using local ML + rule-based checks.
    Always advisory: never auto-approves or auto-rejects claims.
    """
    policy = claim.policy
    customer = claim.customer
    days_since_start = (claim.incident_date - policy.start_date).days

    prior_claims = Claim.objects.filter(customer=customer).exclude(pk=claim.pk)
    prior_claims_count = prior_claims.count()
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_claims_30d = prior_claims.filter(created_at__gte=thirty_days_ago).count()

    duplicate_pattern = prior_claims.filter(
        policy=policy,
        incident_date=claim.incident_date,
        claim_amount=claim.claim_amount,
    ).exists()

    inconsistency_reasons = []
    if claim.incident_date < policy.start_date:
        inconsistency_reasons.append(
            f'Incident date ({claim.incident_date}) precedes policy start date ({policy.start_date}).'
        )
    if claim.incident_date > policy.end_date:
        inconsistency_reasons.append(
            f'Incident date ({claim.incident_date}) is after policy end date ({policy.end_date}).'
        )
    if claim.claim_amount > policy.coverage_amount:
        inconsistency_reasons.append(
            f'Requested claim amount (₹{claim.claim_amount}) exceeds sum insured (₹{policy.coverage_amount}).'
        )

    result = evaluate_claim_fraud(
        claim_amount=float(claim.claim_amount),
        policy_coverage_amount=float(policy.coverage_amount),
        days_since_policy_start=days_since_start,
        prior_claims_count=prior_claims_count,
        recent_claims_30d=recent_claims_30d,
        duplicate_reference_or_pattern=duplicate_pattern,
        inconsistent_dates_or_details=bool(inconsistency_reasons),
        inconsistency_reasons=inconsistency_reasons,
    )

    alert = FraudAlert.objects.create(
        claim=claim,
        fraud_score=Decimal(str(result['fraud_score'])),
        severity=result['severity'],
        suspicious_indicators=result['suspicious_indicators'],
        explanation=result['explanation'],
        review_recommendation=result['review_recommendation'],
        status=FraudAlert.Status.OPEN if result['should_create_alert'] else FraudAlert.Status.DISMISSED,
        resolution_notes='' if result['should_create_alert'] else 'Auto-classified low risk baseline (advisory).',
        is_advisory=True,
    )

    if result['severity'] in ('HIGH', 'CRITICAL'):
        notify_admins(
            notification_type='ADMIN_ALERT',
            title=f"{result['severity']} Fraud Alert: {claim.claim_reference}",
            message=(
                f"Advisory fraud score {result['fraud_score']}/100 for claim "
                f"{claim.claim_reference} (₹{claim.claim_amount}). Human review required."
            ),
            link_url='/admin/fraud-alerts',
        )

    return alert


evaluate_and_save_risk_assessment = run_and_store_risk_assessment
evaluate_claim_fraud_and_alert = evaluate_and_store_fraud_alert
