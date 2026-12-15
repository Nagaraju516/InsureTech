from decimal import Decimal
import pytest


@pytest.mark.unit
@pytest.mark.django_db
@pytest.mark.parametrize(
    'payload',
    [
        {'category_code': 'HEALTH', 'coverage_amount': 500000, 'duration_years': 2, 'customer_age': 48, 'smoker': True},
        {'category_code': 'LIFE', 'coverage_amount': 2000000, 'duration_years': 10, 'customer_age': 34},
        {'category_code': 'VEHICLE', 'coverage_amount': 800000, 'duration_years': 1, 'customer_age': 29, 'vehicle_type': 'CAR'},
        {'category_code': 'PROPERTY', 'coverage_amount': 4000000, 'duration_years': 5, 'customer_age': 42, 'fire_protection': True},
    ],
)
def test_premium_calculator_handles_all_four_categories(api_client, seeded_catalog, payload):
    res = api_client.post('/api/premiums/calculate/', payload, format='json')
    assert res.status_code == 200
    assert Decimal(str(res.data['final_premium'])) > Decimal('0.00')
    assert res.data['is_illustrative'] is True
    assert 'breakdown' in res.data


@pytest.mark.unit
@pytest.mark.django_db
def test_premium_calculator_rejects_negative_coverage(api_client, seeded_catalog):
    res = api_client.post(
        '/api/premiums/calculate/',
        {'category_code': 'HEALTH', 'coverage_amount': -100, 'duration_years': 1, 'customer_age': 30},
        format='json',
    )
    assert res.status_code == 400
