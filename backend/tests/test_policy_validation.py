import pytest


@pytest.mark.django_db
def test_vehicle_property_validation_bounds_and_cancel(api_client, seeded_catalog, customer_user):
    api_client.force_authenticate(user=customer_user)
    veh = seeded_catalog['products']['VEHICLE']
    prop = seeded_catalog['products']['PROPERTY']

    # Vehicle requires registration
    assert api_client.post(
        '/api/policies/purchase/',
        {'product_id': veh.id, 'coverage_amount': '300000.00', 'duration_years': 1},
        format='json',
    ).status_code == 400

    # Property requires address & value
    assert api_client.post(
        '/api/policies/purchase/',
        {'product_id': prop.id, 'coverage_amount': '500000.00', 'duration_years': 1},
        format='json',
    ).status_code == 400

    # Out-of-bounds coverage rejected
    assert api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': veh.id,
            'coverage_amount': '10000.00',
            'duration_years': 1,
            'vehicle_registration': 'KA-01-AA-1111',
        },
        format='json',
    ).status_code == 400

    # Valid property purchase includes days_until_expiry and can be cancelled while PENDING_PAYMENT
    ok_prop = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': prop.id,
            'coverage_amount': '1000000.00',
            'duration_years': 2,
            'property_address': '101 Park Street, Pune',
            'property_value': '3000000.00',
        },
        format='json',
    )
    assert ok_prop.status_code == 201
    assert ok_prop.data['days_until_expiry'] >= 700
    pol_id = ok_prop.data['id']

    cancel_res = api_client.post(
        f'/api/policies/{pol_id}/cancel/',
        {'reason': 'Unit test cancellation'},
        format='json',
    )
    assert cancel_res.status_code == 200
    assert cancel_res.data['status'] == 'CANCELLED'
