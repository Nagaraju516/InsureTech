import pytest


@pytest.mark.django_db
def test_compare_premium_tiers_ordering_and_validation(api_client, seeded_catalog):
    for cat in ('HEALTH', 'LIFE', 'VEHICLE', 'PROPERTY'):
        res = api_client.post(
            '/api/premiums/compare-tiers/',
            {
                'category_code': cat,
                'coverage_amount': 500000,
                'duration_years': 2,
                'customer_age': 34,
            },
            format='json',
        )
        assert res.status_code == 200
        assert res.data['is_illustrative'] is True
        tiers = {t['tier']: float(t['final_premium']) for t in res.data['tiers']}
        assert tiers['BASIC'] <= tiers['STANDARD'] <= tiers['COMPREHENSIVE']

    bad = api_client.post(
        '/api/premiums/compare-tiers/',
        {'category_code': 'INVALID', 'coverage_amount': 500000},
        format='json',
    )
    assert bad.status_code == 400
