import pytest

from ai_engine.fraud_detection.fraud_detector import classify_fraud_severity


@pytest.mark.ai
@pytest.mark.parametrize(
    'score,expected_sev',
    [
        (0.0, 'LOW'),
        (24.99, 'LOW'),
        (25.0, 'MEDIUM'),
        (49.99, 'MEDIUM'),
        (50.0, 'HIGH'),
        (74.99, 'HIGH'),
        (75.0, 'CRITICAL'),
        (99.0, 'CRITICAL'),
    ],
)
def test_classify_fraud_severity_thresholds(score, expected_sev):
    sev, rec = classify_fraud_severity(score)
    assert sev == expected_sev
    assert len(rec) > 10
