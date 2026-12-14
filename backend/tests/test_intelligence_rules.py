import pytest
from ai_engine.prediction.risk_assessor import assess_underwriting_risk


@pytest.mark.django_db
def test_fraud_rules_catalog_and_risk_top_driver(api_client, customer_user, admin_user):
    res = assess_underwriting_risk(
        age=62,
        category_code='LIFE',
        coverage_amount=2500000,
        duration_years=20,
        declared_risk_factors={'smoker': True},
    )
    assert 'top_risk_driver' in res
    assert res['top_risk_driver']

    api_client.force_authenticate(user=customer_user)
    assert api_client.get('/api/intelligence/fraud-rules/').status_code == 403

    api_client.force_authenticate(user=admin_user)
    rules_res = api_client.get('/api/intelligence/fraud-rules/')
    assert rules_res.status_code == 200
    assert rules_res.data['is_advisory'] is True
    assert len(rules_res.data['rules']) >= 7
