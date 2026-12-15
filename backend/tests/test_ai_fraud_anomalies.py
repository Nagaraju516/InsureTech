import pytest

from ai_engine.fraud_detection.fraud_detector import evaluate_claim_fraud


@pytest.mark.ai
def test_fraud_detector_triggers_explainable_anomaly_codes_and_advisory_flag():
    suspicious = evaluate_claim_fraud(
        claim_amount=600000.0,
        policy_coverage_amount=500000.0,
        days_since_policy_start=5,
        prior_claims_count=4,
        recent_claims_30d=2,
        duplicate_reference_or_pattern=True,
        inconsistent_dates_or_details=True,
        inconsistency_reasons=['Incident predates policy inception.'],
    )
    codes = {ind['code'] for ind in suspicious['suspicious_indicators']}
    assert 'EXCEEDS_COVERAGE' in codes
    assert 'EARLY_CLAIM_AFTER_INCEPTION' in codes
    assert 'HIGH_CLAIM_FREQUENCY_30D' in codes
    assert 'DUPLICATE_CLAIM_PATTERN' in codes
    assert 'POLICY_CLAIM_INCONSISTENCY' in codes
    assert suspicious['severity'] == 'CRITICAL'
    assert suspicious['should_create_alert'] is True
    assert suspicious['is_advisory'] is True

    clean = evaluate_claim_fraud(
        claim_amount=25000.0,
        policy_coverage_amount=500000.0,
        days_since_policy_start=240,
        prior_claims_count=0,
        recent_claims_30d=0,
        duplicate_reference_or_pattern=False,
        inconsistent_dates_or_details=False,
    )
    assert clean['severity'] == 'LOW'
    assert clean['is_advisory'] is True
