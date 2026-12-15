import pytest

from ai_engine.prediction.risk_assessor import assess_underwriting_risk


@pytest.mark.ai
def test_risk_score_scales_with_risk_factors_and_stays_advisory():
    low_profile = assess_underwriting_risk(
        age=28,
        category_code='HEALTH',
        coverage_amount=250000,
        duration_years=1,
        declared_risk_factors={'smoker': False, 'pre_existing_conditions': False},
    )
    high_profile = assess_underwriting_risk(
        age=66,
        category_code='HEALTH',
        coverage_amount=2500000,
        duration_years=15,
        declared_risk_factors={'smoker': True, 'pre_existing_conditions': True},
    )
    assert 5.0 <= low_profile['risk_score'] <= 98.0
    assert 5.0 <= high_profile['risk_score'] <= 98.0
    assert high_profile['risk_score'] > low_profile['risk_score']
    assert low_profile['is_advisory'] is True and high_profile['is_advisory'] is True
    assert len(high_profile['contributing_factors']) >= 3
