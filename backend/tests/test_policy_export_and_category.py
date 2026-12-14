import pytest


@pytest.mark.django_db
def test_admin_policy_csv_export_and_category_detail(api_client, seeded_catalog, customer_user, admin_user):
    cat_res = api_client.get('/api/insurance/categories/HEALTH/')
    assert cat_res.status_code == 200
    assert cat_res.data['code'] == 'HEALTH'
    assert api_client.get('/api/insurance/categories/UNKNOWN/').status_code == 404

    api_client.force_authenticate(user=customer_user)
    prod = seeded_catalog['products']['HEALTH']
    api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod.id, 'coverage_amount': '300000.00', 'duration_years': 1},
        format='json',
    )
    assert api_client.get('/api/policies/admin/export-csv/').status_code == 403

    api_client.force_authenticate(user=admin_user)
    csv_res = api_client.get('/api/policies/admin/export-csv/')
    assert csv_res.status_code == 200
    assert 'text/csv' in csv_res['Content-Type']
    assert 'Policy Number' in csv_res.content.decode('utf-8')
