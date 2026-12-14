from datetime import timedelta
import pytest
from django.utils import timezone
from apps.accounts.models import PasswordResetToken


@pytest.mark.django_db
def test_deep_health_check_and_inactive_login_rejection(api_client, customer_user):
    health = api_client.get('/api/auth/health/?deep=true')
    assert health.status_code == 200
    assert health.data['database'] == 'connected'

    # Deactivated account cannot log in
    customer_user.is_active = False
    customer_user.save(update_fields=['is_active'])
    res = api_client.post(
        '/api/auth/login/',
        {'username': 'cust1', 'password': 'StrongPassword!123'},
        format='json',
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_expired_and_reused_password_reset_token_rejected(api_client, customer_user):
    expired = PasswordResetToken.objects.create(
        user=customer_user,
        token='expired-demo-token-123',
        expires_at=timezone.now() - timedelta(minutes=5),
    )
    res_exp = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': expired.token,
            'new_password': 'NewValidPass!123',
            'confirm_password': 'NewValidPass!123',
        },
        format='json',
    )
    assert res_exp.status_code == 400

    req = api_client.post('/api/auth/password-reset/request/', {'email': customer_user.email}, format='json')
    tok = req.data['demo_reset_token']
    ok = api_client.post(
        '/api/auth/password-reset/confirm/',
        {'token': tok, 'new_password': 'NewValidPass!123', 'confirm_password': 'NewValidPass!123'},
        format='json',
    )
    assert ok.status_code == 200

    # Reusing the same token fails
    reuse = api_client.post(
        '/api/auth/password-reset/confirm/',
        {'token': tok, 'new_password': 'AnotherPass!123', 'confirm_password': 'AnotherPass!123'},
        format='json',
    )
    assert reuse.status_code == 400
