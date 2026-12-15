import pytest


@pytest.mark.security
@pytest.mark.django_db
def test_cross_customer_idor_blocked_on_policy_detail_certificate_and_cancel(
    api_client, customer_user, second_customer_user, admin_user, seeded_catalog
):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['VEHICLE'].id
    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '700000.00', 'duration_years': 1, 'vehicle_registration': 'MH12AB1234'},
        format='json',
    )
    assert purchase.status_code == 201
    policy_id = purchase.data['id']

    # Second customer must be blocked from viewing, PDF download, or cancelling
    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/policies/{policy_id}/').status_code == 403
    assert api_client.get(f'/api/policies/{policy_id}/certificate/').status_code == 403
    assert api_client.post(f'/api/policies/{policy_id}/cancel/', {}, format='json').status_code == 403

    # Admin can download PDF certificate
    api_client.force_authenticate(user=admin_user)
    cert = api_client.get(f'/api/policies/{policy_id}/certificate/')
    assert cert.status_code == 200
    assert cert['Content-Type'] == 'application/pdf'
