import pytest


@pytest.mark.integration
@pytest.mark.django_db
def test_customer_dashboard_kpis_reflect_purchased_active_policy(api_client, customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)
    health_id = seeded_catalog['products']['HEALTH'].id

    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': health_id, 'coverage_amount': '500000.00', 'duration_years': 1},
        format='json',
    )
    assert purchase.status_code == 201
    policy_id = purchase.data['id']

    dash_pending = api_client.get('/api/customers/dashboard/')
    assert dash_pending.status_code == 200
    assert dash_pending.data['stats']['pending_payment_policies'] == 1
    assert dash_pending.data['stats']['active_policies'] == 0

    pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    assert pay.status_code == 201

    dash_active = api_client.get('/api/customers/dashboard/')
    assert dash_active.status_code == 200
    assert dash_active.data['stats']['active_policies'] == 1
    assert len(dash_active.data['coverage_by_category']) == 1
    assert dash_active.data['coverage_by_category'][0]['category'] == 'HEALTH'
