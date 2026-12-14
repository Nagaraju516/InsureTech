import pytest


@pytest.mark.django_db
def test_admin_payment_summary_and_rbac(api_client, seeded_catalog, customer_user, admin_user):
    api_client.force_authenticate(user=customer_user)
    prod = seeded_catalog['products']['HEALTH']

    pur = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod.id, 'coverage_amount': '300000.00', 'duration_years': 1},
        format='json',
    )
    pol_id = pur.data['id']

    api_client.post('/api/payments/simulate/', {'policy_id': pol_id, 'simulate_outcome': 'FAILURE'}, format='json')
    api_client.post('/api/payments/simulate/', {'policy_id': pol_id, 'simulate_outcome': 'SUCCESS', 'payment_method': 'SIMULATED_UPI'}, format='json')

    # Customer cannot access admin payment summary
    assert api_client.get('/api/payments/admin/summary/').status_code == 403

    api_client.force_authenticate(user=admin_user)
    res = api_client.get('/api/payments/admin/summary/')
    assert res.status_code == 200
    assert res.data['total_transactions'] == 2
    assert res.data['successful_transactions'] == 1
    assert res.data['failed_transactions'] == 1
    assert res.data['success_rate_percent'] == 50.0
    assert len(res.data['by_method']) >= 1
