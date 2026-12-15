import pytest
from rest_framework_simplejwt.tokens import AccessToken


@pytest.mark.security
@pytest.mark.django_db
def test_login_issues_jwt_with_role_and_username_claims(api_client, customer_user, admin_user):
    cust_res = api_client.post(
        '/api/auth/login/',
        {'username': customer_user.username, 'password': 'StrongPassword!123'},
        format='json',
    )
    assert cust_res.status_code == 200
    cust_token = AccessToken(cust_res.data['access'])
    assert cust_token['role'] == 'CUSTOMER'
    assert cust_token['username'] == customer_user.username

    admin_res = api_client.post(
        '/api/auth/login/',
        {'username': admin_user.username, 'password': 'AdminStrong!123'},
        format='json',
    )
    assert admin_res.status_code == 200
    admin_token = AccessToken(admin_res.data['access'])
    assert admin_token['role'] == 'ADMIN'
    assert admin_token['username'] == admin_user.username


@pytest.mark.security
@pytest.mark.django_db
def test_tampered_jwt_is_rejected_with_401(api_client, customer_user):
    res = api_client.post(
        '/api/auth/login/',
        {'username': customer_user.username, 'password': 'StrongPassword!123'},
        format='json',
    )
    access = res.data['access']
    tampered = access[:-4] + ('ABCD' if not access.endswith('ABCD') else 'WXYZ')
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {tampered}')
    me_res = api_client.get('/api/auth/me/')
    assert me_res.status_code == 401
