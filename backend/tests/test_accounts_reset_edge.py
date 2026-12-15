from datetime import timedelta
import pytest
from django.utils import timezone

from apps.accounts.models import PasswordResetToken


@pytest.mark.security
@pytest.mark.django_db
def test_password_reset_rejects_expired_and_reused_tokens(api_client, customer_user):
    req = api_client.post(
        '/api/auth/password-reset/request/',
        {'email': customer_user.email},
        format='json',
    )
    assert req.status_code == 200
    token_value = req.data['demo_reset_token']
    assert token_value

    # Force expiry into the past
    token_obj = PasswordResetToken.objects.get(token=token_value)
    token_obj.expires_at = timezone.now() - timedelta(minutes=1)
    token_obj.save(update_fields=['expires_at'])

    expired = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': token_value,
            'new_password': 'NewStrongPass#2026',
            'confirm_password': 'NewStrongPass#2026',
        },
        format='json',
    )
    assert expired.status_code == 400

    # Fresh request should work once, then fail reuse
    req2 = api_client.post(
        '/api/auth/password-reset/request/',
        {'email': customer_user.email},
        format='json',
    )
    valid_token = req2.data['demo_reset_token']
    ok = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': valid_token,
            'new_password': 'NewStrongPass#2026',
            'confirm_password': 'NewStrongPass#2026',
        },
        format='json',
    )
    assert ok.status_code == 200

    reuse = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': valid_token,
            'new_password': 'AnotherStrongPass#2026',
            'confirm_password': 'AnotherStrongPass#2026',
        },
        format='json',
    )
    assert reuse.status_code == 400


@pytest.mark.security
@pytest.mark.django_db
def test_password_reset_unknown_email_returns_generic_200_with_null_token(api_client):
    res = api_client.post(
        '/api/auth/password-reset/request/',
        {'email': 'nonexistent_user@example.local'},
        format='json',
    )
    assert res.status_code == 200
    assert res.data['demo_reset_token'] is None
