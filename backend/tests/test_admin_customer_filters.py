import pytest


@pytest.mark.security
@pytest.mark.django_db
def test_admin_customer_city_filter_and_rbac(api_client, customer_user, second_customer_user, admin_user):
    api_client.force_authenticate(user=customer_user)
    forbidden = api_client.get('/api/customers/?city=Pune')
    assert forbidden.status_code == 403

    api_client.force_authenticate(user=admin_user)
    res = api_client.get('/api/customers/?city=Pune')
    assert res.status_code == 200
    items = res.data['results'] if isinstance(res.data, dict) and 'results' in res.data else res.data
    assert len(items) == 1
    assert items[0]['username'] == customer_user.username
