import pytest


@pytest.mark.unit
@pytest.mark.django_db
def test_register_validates_username_format_and_normalizes_email(api_client):
    bad = api_client.post(
        '/api/auth/register/',
        {
            'username': 'bad name!@#',
            'email': 'Bad@Example.local',
            'password': 'StrongPassword!123',
            'confirm_password': 'StrongPassword!123',
            'first_name': 'Bad',
            'last_name': 'User',
        },
        format='json',
    )
    assert bad.status_code == 400
    assert 'username' in bad.data

    ok = api_client.post(
        '/api/auth/register/',
        {
            'username': '  clean_user_24  ',
            'email': '  CleanUser24@Example.LOCAL ',
            'password': 'StrongPassword!123',
            'confirm_password': 'StrongPassword!123',
            'first_name': 'Clean',
            'last_name': 'User',
        },
        format='json',
    )
    assert ok.status_code == 201
    assert ok.data['user']['username'] == 'clean_user_24'
    assert ok.data['user']['email'] == 'cleanuser24@example.local'
