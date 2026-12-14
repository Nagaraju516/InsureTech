import pytest


@pytest.mark.django_db
def test_customer_registration_login_and_rbac(api_client, customer_user, admin_user):
    # Register new customer
    reg_res = api_client.post(
        '/api/auth/register/',
        {
            'username': 'new_cust',
            'email': 'new_cust@example.local',
            'password': 'ValidPass!2026',
            'confirm_password': 'ValidPass!2026',
            'first_name': 'Kiran',
            'last_name': 'Das',
            'phone': '+91-9999988888',
        },
        format='json',
    )
    assert reg_res.status_code == 201
    assert reg_res.data['user']['role'] == 'CUSTOMER'
    token = reg_res.data['access']

    # Customer cannot access admin dashboard or customer list
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    assert api_client.get('/api/analytics/dashboard/').status_code == 403
    assert api_client.get('/api/customers/').status_code == 403
    assert api_client.get('/api/auth/me/').status_code == 200

    # Local password reset demo workflow
    req_res = api_client.post('/api/auth/password-reset/request/', {'email': 'new_cust@example.local'}, format='json')
    assert req_res.status_code == 200
    demo_token = req_res.data['demo_reset_token']
    assert demo_token

    confirm_res = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': demo_token,
            'new_password': 'ResetPass!2026',
            'confirm_password': 'ResetPass!2026',
        },
        format='json',
    )
    assert confirm_res.status_code == 200

    # Login with new password
    api_client.credentials()
    login_res = api_client.post(
        '/api/auth/login/',
        {'username': 'new_cust', 'password': 'ResetPass!2026'},
        format='json',
    )
    assert login_res.status_code == 200
    assert 'access' in login_res.data

    # Admin login can access admin dashboard
    admin_login = api_client.post(
        '/api/auth/login/',
        {'username': 'admin1', 'password': 'AdminStrong!123'},
        format='json',
    )
    assert admin_login.status_code == 200
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_login.data['access']}")
    assert api_client.get('/api/analytics/dashboard/').status_code == 200


@pytest.mark.django_db
def test_customer_profile_update_and_dashboard(api_client, customer_user):
    api_client.force_authenticate(user=customer_user)
    patch_res = api_client.patch(
        '/api/customers/me/',
        {'city': 'Hyderabad', 'occupation': 'Analyst'},
        format='json',
    )
    assert patch_res.status_code == 200
    assert patch_res.data['city'] == 'Hyderabad'

    dash_res = api_client.get('/api/customers/dashboard/')
    assert dash_res.status_code == 200
    assert 'stats' in dash_res.data
    assert dash_res.data['profile']['city'] == 'Hyderabad'
