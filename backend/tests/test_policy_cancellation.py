import pytest

from apps.analytics.models import AuditLog


@pytest.mark.integration
@pytest.mark.django_db
def test_customer_cancels_pending_policy_only_and_logs_audit(api_client, customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['HEALTH'].id

    p1 = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '300000.00', 'duration_years': 1},
        format='json',
    )
    assert p1.status_code == 201
    pid1 = p1.data['id']

    cancel_ok = api_client.post(f'/api/policies/{pid1}/cancel/', {'reason': 'Selected wrong plan'}, format='json')
    assert cancel_ok.status_code == 200
    assert cancel_ok.data['status'] == 'CANCELLED'
    assert cancel_ok.data['metadata']['cancellation_reason'] == 'Selected wrong plan'
    assert AuditLog.objects.filter(actor=customer_user, action='POLICY_CANCELLED', entity_id=pid1).exists()

    # Duplicate cancel rejected
    cancel_dup = api_client.post(f'/api/policies/{pid1}/cancel/', {}, format='json')
    assert cancel_dup.status_code == 400

    # Active policy cannot be cancelled by customer
    p2 = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '300000.00', 'duration_years': 1},
        format='json',
    )
    pid2 = p2.data['id']
    api_client.post(
        '/api/payments/simulate/',
        {'policy_id': pid2, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    cancel_active = api_client.post(f'/api/policies/{pid2}/cancel/', {}, format='json')
    assert cancel_active.status_code == 400
