import pytest


@pytest.mark.django_db
def test_session_info_and_refresh_blacklist_on_logout(api_client, customer_user):
    login = api_client.post(
        '/api/auth/login/',
        {'username': 'cust1', 'password': 'StrongPassword!123'},
        format='json',
    )
    assert login.status_code == 200
    access = login.data['access']
    refresh = login.data['refresh']

    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
    sess = api_client.get('/api/auth/session-info/')
    assert sess.status_code == 200
    assert sess.data['user']['username'] == 'cust1'
    assert 'active_policies' in sess.data

    logout = api_client.post('/api/auth/logout/', {'refresh': refresh}, format='json')
    assert logout.status_code == 200

    # Refresh token should now be blacklisted
    ref = api_client.post('/api/auth/refresh/', {'refresh': refresh}, format='json')
    assert ref.status_code == 401
