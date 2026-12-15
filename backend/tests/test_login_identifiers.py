import pytest

from apps.analytics.models import AuditLog


@pytest.mark.integration
@pytest.mark.django_db
def test_login_supports_case_insensitive_email_and_logs_audit(api_client, customer_user):
    res = api_client.post(
        '/api/auth/login/',
        {'username': customer_user.email.upper(), 'password': 'StrongPassword!123'},
        format='json',
    )
    assert res.status_code == 200
    assert res.data['user']['username'] == customer_user.username
    assert AuditLog.objects.filter(actor=customer_user, action='USER_LOGIN').exists()


@pytest.mark.security
@pytest.mark.django_db
def test_deactivated_user_cannot_login(api_client, customer_user):
    customer_user.is_active = False
    customer_user.save(update_fields=['is_active'])
    res = api_client.post(
        '/api/auth/login/',
        {'username': customer_user.username, 'password': 'StrongPassword!123'},
        format='json',
    )
    assert res.status_code == 400
