import pytest


@pytest.mark.security
@pytest.mark.django_db
def test_payment_receipt_json_and_pdf_block_other_customer_and_allow_owner_or_admin(
    api_client, customer_user, second_customer_user, admin_user, seeded_catalog
):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['HEALTH'].id
    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '350000.00', 'duration_years': 1},
        format='json',
    )
    policy_id = purchase.data['id']

    pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    assert pay.status_code == 201
    pay_id = pay.data['id']

    # Duplicate payment for already active policy rejected cleanly
    dup = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    assert dup.status_code == 400

    # Other customer blocked from JSON receipt & PDF receipt
    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/payments/{pay_id}/receipt/').status_code == 403
    assert api_client.get(f'/api/payments/{pay_id}/receipt-pdf/').status_code == 403

    # Owner and admin succeed
    api_client.force_authenticate(user=customer_user)
    assert api_client.get(f'/api/payments/{pay_id}/receipt/').status_code == 200

    api_client.force_authenticate(user=admin_user)
    pdf_res = api_client.get(f'/api/payments/{pay_id}/receipt-pdf/')
    assert pdf_res.status_code == 200
    assert pdf_res['Content-Type'] == 'application/pdf'
