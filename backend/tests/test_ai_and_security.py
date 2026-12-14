from ai_engine.fraud_detection.fraud_detector import evaluate_claim_fraud
from ai_engine.prediction.risk_assessor import assess_underwriting_risk
from ai_engine.training.train_models import train_all_local_models


def test_local_ai_training_and_risk_scoring():
    meta = train_all_local_models()
    assert meta['risk_samples'] >= 500
    assert meta['fraud_samples'] >= 500

    low_risk = assess_underwriting_risk(
        age=26,
        category_code='HEALTH',
        coverage_amount=300000,
        duration_years=1,
        declared_risk_factors={'smoker': False, 'pre_existing_conditions': False},
    )
    high_risk = assess_underwriting_risk(
        age=64,
        category_code='HEALTH',
        coverage_amount=3000000,
        duration_years=10,
        declared_risk_factors={'smoker': True, 'pre_existing_conditions': True},
    )
    assert 0 <= low_risk['risk_score'] <= 100
    assert 0 <= high_risk['risk_score'] <= 100
    assert high_risk['risk_score'] > low_risk['risk_score']
    assert low_risk['is_advisory'] is True


def test_local_fraud_detector_flags_anomalous_claims_advisory_only():
    normal = evaluate_claim_fraud(
        claim_amount=25000,
        policy_coverage_amount=500000,
        days_since_policy_start=180,
        prior_claims_count=0,
        recent_claims_30d=0,
        duplicate_reference_or_pattern=False,
        inconsistent_dates_or_details=False,
    )
    suspicious = evaluate_claim_fraud(
        claim_amount=550000,
        policy_coverage_amount=500000,
        days_since_policy_start=3,
        prior_claims_count=4,
        recent_claims_30d=3,
        duplicate_reference_or_pattern=True,
        inconsistent_dates_or_details=True,
        inconsistency_reasons=['Claim exceeds coverage'],
    )
    assert suspicious['fraud_score'] > normal['fraud_score']
    assert suspicious['severity'] in ('HIGH', 'CRITICAL')
    assert suspicious['is_advisory'] is True
    assert len(suspicious['suspicious_indicators']) >= 3
