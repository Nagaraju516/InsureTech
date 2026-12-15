from decimal import Decimal
import pytest


@pytest.mark.integration
@pytest.mark.django_db
def test_category_list_and_detail_expose_active_product_stats(api_client, seeded_catalog):
    res = api_client.get('/api/insurance/categories/')
    assert res.status_code == 200
    health = next(item for item in res.data if item['code'] == 'HEALTH')
    assert health['product_count'] == 1
    assert Decimal(str(health['min_base_rate_percent'])) == Decimal('1.8000')
    assert Decimal(str(health['max_coverage_limit'])) == Decimal('2500000.00')

    detail = api_client.get('/api/insurance/categories/HEALTH/')
    assert detail.status_code == 200
    assert Decimal(str(detail.data['max_coverage_limit'])) == Decimal('2500000.00')
