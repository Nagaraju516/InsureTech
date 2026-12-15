import pytest


@pytest.mark.ai
@pytest.mark.django_db
def test_what_if_simulator_calculates_positive_reduction_for_mitigable_risk(api_client, customer_user, admin_user):
    res = api_client.post(
        '/api/intelligence/risk/what-if/',
        {
            'category_code': 'HEALTH',
            'age': 42,
            'coverage_amount': 1000000,
            'duration_years': 5,
            'smoker': True,
        },
        format='json',
    )
    assert res.status_code == 200
    assert res.data['is_advisory'] is True
    assert res.data['risk_score_reduction'] > 0
    assert res.data['mitigated']['risk_score'] < res.data['baseline']['risk_score']

    # Admin-only metrics endpoint enforces RBAC
    api_client.force_authenticate(user=customer_user)
    assert api_client.get('/api/intelligence/models/metrics/').status_code == 403

    api_client.force_authenticate(user=admin_user)
    metrics_res = api_client.get('/api/intelligence/models/metrics/')
    assert metrics_res.status_code == 200
    assert 'risk_assessment_metrics' in metrics_res.data
