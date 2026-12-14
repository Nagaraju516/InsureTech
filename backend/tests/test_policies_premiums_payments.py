import pytest


@pytest.mark.django_db
def test_categories_products_compare_and_admin_toggle(api_client, seeded_catalog, customer_user, admin_user):
    cats_res = api_client.get('/api/insurance/categories/')
    assert cats_res.status_code == 200
    assert len(cats_res.data) == 4

    prods_res = api_client.get('/api/insurance/products/?category=HEALTH')
    assert prods_res.status_code == 200
    assert prods_res.data['count'] == 1

    h_id = seeded_catalog['products']['HEALTH'].id
    l_id = seeded_catalog['products']['LIFE'].id
    cmp_res = api_client.get(f'/api/insurance/products/compare/?ids={h_id},{l_id}')
    assert cmp_res.status_code == 200
    assert cmp_res.data['count'] == 2

    # Customer blocked from creating product
    api_client.force_authenticate(user=customer_user)
    assert api_client.post('/api/insurance/products/', {}, format='json').status_code == 403

    # Admin can toggle product active status
    api_client.force_authenticate(user=admin_user)
    toggle_res = api_client.post(f'/api/insurance/products/{h_id}/toggle-active/')
    assert toggle_res.status_code == 200
    assert toggle_res.data['is_active'] is False


@pytest.mark.django_db
def test_premium_calculator_all_four_categories_and_boundaries(api_client, seeded_catalog, customer_user):
    api_client.force_authenticate(user=customer_user)
    payloads = [
        {'category_code': 'HEALTH', 'coverage_amount': 500000, 'duration_years': 2, 'customer_age': 50, 'family_members_count': 3, 'smoker': True},
        {'category_code': 'LIFE', 'coverage_amount': 2000000, 'duration_years': 15, 'customer_age': 45, 'occupation_risk': 'HIGH', 'critical_illness_rider': True},
        {'category_code': 'VEHICLE', 'coverage_amount': 600000, 'duration_years': 1, 'customer_age': 22, 'vehicle_type': 'CAR', 'vehicle_age_years': 7, 'no_claim_bonus_years': 2},
        {'category_code': 'PROPERTY', 'coverage_amount': 3000000, 'duration_years': 5, 'customer_age': 38, 'property_type': 'COMMERCIAL', 'building_age_years': 20, 'natural_disaster_zone': True},
    ]
    for payload in payloads:
        res = api_client.post('/api/premiums/calculate/', payload, format='json')
        assert res.status_code == 200
        assert res.data['is_illustrative'] is True
        assert float(res.data['final_premium']) > 0
        assert 'disclaimer' in res.data['breakdown']

    # Boundary invalid coverage < 1000
    bad_res = api_client.post(
        '/api/premiums/calculate/',
        {'category_code': 'HEALTH', 'coverage_amount': 500, 'duration_years': 1, 'customer_age': 30},
        format='json',
    )
    assert bad_res.status_code == 400


@pytest.mark.django_db
def test_policy_purchase_simulated_payment_and_renewal(api_client, seeded_catalog, customer_user):
    api_client.force_authenticate(user=customer_user)
    life_prod = seeded_catalog['products']['LIFE']

    # Missing nominee for LIFE should fail validation
    bad_pur = api_client.post(
        '/api/policies/purchase/',
        {'product_id': life_prod.id, 'coverage_amount': '1000000.00', 'duration_years': 10},
        format='json',
    )
    assert bad_pur.status_code == 400

    # Valid LIFE purchase
    pur = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': life_prod.id,
            'coverage_amount': '1000000.00',
            'duration_years': 10,
            'nominee_name': 'Suresh Rao',
            'nominee_relationship': 'Father',
        },
        format='json',
    )
    assert pur.status_code == 201
    pol_id = pur.data['id']
    assert pur.data['status'] == 'PENDING_PAYMENT'
    assert 'advisory_risk_assessment' in pur.data

    # Card details must be rejected
    card_reject = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': pol_id, 'card_number': '4111111111111111'},
        format='json',
    )
    assert card_reject.status_code == 400

    # Simulated failure keeps policy PENDING_PAYMENT
    fail_pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': pol_id, 'simulate_outcome': 'FAILURE'},
        format='json',
    )
    assert fail_pay.status_code == 402
    assert fail_pay.data['status'] == 'FAILED'

    # Simulated success activates policy and generates receipt
    ok_pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': pol_id, 'simulate_outcome': 'SUCCESS', 'payment_method': 'SIMULATED_UPI'},
        format='json',
    )
    assert ok_pay.status_code == 201
    assert ok_pay.data['status'] == 'SUCCESS'
    pay_id = ok_pay.data['id']

    rcpt = api_client.get(f'/api/payments/{pay_id}/receipt/')
    assert rcpt.status_code == 200
    assert rcpt.data['receipt_number'].startswith('RCP-')

    # Renew active policy
    renew_res = api_client.post(f'/api/policies/{pol_id}/renew/', {'duration_years': 2}, format='json')
    assert renew_res.status_code == 200
    assert renew_res.data['renewal_quote']['duration_years'] == 2
