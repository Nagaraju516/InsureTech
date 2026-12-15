import pytest

from apps.analytics.models import AuditLog
from apps.policies.models import Policy


@pytest.mark.integration
@pytest.mark.django_db
def test_policy_renewal_quote_flow_and_cancelled_rejection(api_client, customer_user, second_customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['PROPERTY'].id

    purchase = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': prod_id,
            'coverage_amount': '1000000.00',
            'duration_years': 2,
            'property_address': '42 Park Street',
            'property_value': '2500000.00',
        },
        format='json',
    )
    assert purchase.status_code == 201
    policy_id = purchase.data['id']

    # Pay to activate
    pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    assert pay.status_code == 201

    # Non-owner gets 404
    api_client.force_authenticate(user=second_customer_user)
    non_owner = api_client.post(f'/api/policies/{policy_id}/renew/', {'duration_years': 2}, format='json')
    assert non_owner.status_code == 404

    # Owner initiates renewal quote
    api_client.force_authenticate(user=customer_user)
    renew = api_client.post(f'/api/policies/{policy_id}/renew/', {'duration_years': 2}, format='json')
    assert renew.status_code == 200
    assert 'renewal_quote' in renew.data
    assert AuditLog.objects.filter(actor=customer_user, action='POLICY_RENEWAL_INITIATED', entity_id=policy_id).exists()

    # Cancelled policy cannot be renewed
    Policy.objects.filter(pk=policy_id).update(status=Policy.Status.CANCELLED)
    cancelled_renew = api_client.post(f'/api/policies/{policy_id}/renew/', {'duration_years': 1}, format='json')
    assert cancelled_renew.status_code == 400
