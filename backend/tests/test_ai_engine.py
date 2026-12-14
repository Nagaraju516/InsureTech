from ai_engine.datasets.synthetic_generator import generate_fraud_dataset, generate_underwriting_dataset
from ai_engine.fraud_detection.fraud_detector import evaluate_claim_fraud
from ai_engine.prediction.risk_assessor import assess_underwriting_risk
from ai_engine.training.evaluate_models import evaluate_local_models
from ai_engine.training.train_models import train_all_local_models


def test_ai_engine_training_risk_and_fraud():
    risk_data = generate_underwriting_dataset(n_samples=100, seed=42)
    fraud_data = generate_fraud_dataset(n_samples=100, seed=108)
    assert len(risk_data) == 100
    assert len(fraud_data) == 100

    summary = train_all_local_models()
    assert summary['risk_samples'] == 640
    assert summary['fraud_samples'] == 640

    metrics = evaluate_local_models()
    assert metrics['risk_assessment_metrics']['holdout_samples'] == 160
    assert metrics['fraud_detection_metrics']['holdout_samples'] == 160

    low_risk = assess_underwriting_risk(
        age=28,
        category_code='HEALTH',
        coverage_amount=300000,
        duration_years=1,
        declared_risk_factors={'smoker': False, 'pre_existing_conditions': False},
    )
    high_risk = assess_underwriting_risk(
        age=66,
        category_code='HEALTH',
        coverage_amount=4000000,
        duration_years=15,
        declared_risk_factors={'smoker': True, 'pre_existing_conditions': True},
    )
    assert 0 <= low_risk['risk_score'] <= 100
    assert 0 <= high_risk['risk_score'] <= 100
    assert high_risk['risk_score'] > low_risk['risk_score']
    assert low_risk['is_advisory'] is True
    assert len(high_risk['contributing_factors']) >= 2

    clean_claim = evaluate_claim_fraud(
        claim_amount=25000,
        policy_coverage_amount=500000,
        days_since_policy_start=180,
        prior_claims_count=0,
        recent_claims_30d=0,
        duplicate_reference_or_pattern=False,
        inconsistent_dates_or_details=False,
    )
    suspicious_claim = evaluate_claim_fraud(
        claim_amount=550000,
        policy_coverage_amount=500000,
        days_since_policy_start=3,
        prior_claims_count=4,
        recent_claims_30d=3,
        duplicate_reference_or_pattern=True,
        inconsistent_dates_or_details=True,
        inconsistency_reasons=['Claim exceeds coverage limit.'],
    )
    assert suspicious_claim['fraud_score'] > clean_claim['fraud_score']
    assert suspicious_claim['severity'] in ('HIGH', 'CRITICAL')
    assert suspicious_claim['is_advisory'] is True
    assert len(suspicious_claim['suspicious_indicators']) >= 3
