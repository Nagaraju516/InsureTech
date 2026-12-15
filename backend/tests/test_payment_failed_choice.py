import pytest


@pytest.mark.unit
@pytest.mark.django_db
@pytest.mark.parametrize('outcome', ['FAILURE', 'FAILED'])
def test_simulate_payment_treats_both_failure_and_failed_choices_as_declined(
    api_client, customer_user, seeded_catalog, outcome
):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['HEALTH'].id
    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '400000.00', 'duration_years': 1},
        format='json',
    )
    assert purchase.status_code == 201
    policy_id = purchase.data['id']

    pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_GATEWAY', 'simulate_outcome': outcome},
        format='json',
    )
    assert pay.status_code == 402
    assert pay.data['status'] == 'FAILED'

    pol_detail = api_client.get(f'/api/policies/{policy_id}/')
    assert pol_detail.status_code == 200
    assert pol_detail.data['status'] == 'PENDING_PAYMENT'
