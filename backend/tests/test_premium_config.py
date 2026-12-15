import pytest


@pytest.mark.unit
@pytest.mark.django_db
def test_premium_config_exposes_tax_rate_tiers_and_disclaimer(api_client):
    res = api_client.get('/api/premiums/config/')
    assert res.status_code == 200
    assert res.data['is_illustrative'] is True
    assert res.data['tax_rate_percent'] >= 0
    assert set(res.data['tiers'].keys()) == {'BASIC', 'STANDARD', 'COMPREHENSIVE'}
    assert 'illustrative' in res.data['disclaimer'].lower()
