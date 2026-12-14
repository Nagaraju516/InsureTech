import pytest


@pytest.mark.django_db
def test_admin_product_create_patch_and_compare_boundaries(api_client, seeded_catalog, admin_user):
    api_client.force_authenticate(user=admin_user)
    cat_id = seeded_catalog['categories']['HEALTH'].id

    # Create new product
    create_res = api_client.post(
        '/api/insurance/products/',
        {
            'category': cat_id,
            'product_code': 'HLTH-SNR-99',
            'name': 'SeniorCare Shield',
            'sub_type': 'Senior Health',
            'summary': 'Senior hospitalization coverage.',
            'coverage_details': ['ICU', 'Daycare'],
            'exclusions': ['Cosmetic'],
            'eligibility_rules': {'min_age': 60, 'max_age': 80},
            'min_coverage_amount': '200000.00',
            'max_coverage_amount': '1500000.00',
            'base_rate_percent': '2.8000',
            'min_duration_years': 1,
            'max_duration_years': 3,
            'is_active': True,
        },
        format='json',
    )
    assert create_res.status_code == 201
    prod_id = create_res.data['id']

    # Update product via PATCH
    patch_res = api_client.patch(
        f'/api/insurance/products/{prod_id}/',
        {'base_rate_percent': '2.9500'},
        format='json',
    )
    assert patch_res.status_code == 200
    assert patch_res.data['base_rate_percent'] == '2.9500'

    # Search filter finds SeniorCare
    search_res = api_client.get('/api/insurance/products/?search=SeniorCare')
    assert search_res.status_code == 200
    assert search_res.data['count'] == 1

    # Compare boundary: 1 product fails (needs 2-4)
    assert api_client.get(f'/api/insurance/products/compare/?ids={prod_id}').status_code == 400
    assert api_client.get('/api/insurance/products/compare/?ids=abc,def').status_code == 400
