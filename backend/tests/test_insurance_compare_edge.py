import pytest


@pytest.mark.unit
@pytest.mark.django_db
def test_product_compare_endpoint_enforces_bounds_and_numeric_ids(api_client, seeded_catalog):
    products = list(seeded_catalog['products'].values())
    ids_two = f"{products[0].id},{products[1].id}"

    ok = api_client.get(f'/api/insurance/products/compare/?ids={ids_two}')
    assert ok.status_code == 200
    assert ok.data['count'] == 2

    only_one = api_client.get(f'/api/insurance/products/compare/?ids={products[0].id}')
    assert only_one.status_code == 400

    too_many = api_client.get('/api/insurance/products/compare/?ids=1,2,3,4,5')
    assert too_many.status_code == 400

    non_numeric = api_client.get('/api/insurance/products/compare/?ids=abc,def')
    assert non_numeric.status_code == 400
