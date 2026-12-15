import pytest

from apps.analytics.models import AuditLog


@pytest.mark.security
@pytest.mark.django_db
def test_change_password_validates_current_and_logs_audit_event(api_client, customer_user):
    api_client.force_authenticate(user=customer_user)

    bad_current = api_client.post(
        '/api/auth/change-password/',
        {
            'current_password': 'WrongPassword!123',
            'new_password': 'BrandNewPassword#2026',
            'confirm_password': 'BrandNewPassword#2026',
        },
        format='json',
    )
    assert bad_current.status_code == 400

    mismatch = api_client.post(
        '/api/auth/change-password/',
        {
            'current_password': 'StrongPassword!123',
            'new_password': 'BrandNewPassword#2026',
            'confirm_password': 'DifferentPassword#2026',
        },
        format='json',
    )
    assert mismatch.status_code == 400

    ok = api_client.post(
        '/api/auth/change-password/',
        {
            'current_password': 'StrongPassword!123',
            'new_password': 'BrandNewPassword#2026',
            'confirm_password': 'BrandNewPassword#2026',
        },
        format='json',
    )
    assert ok.status_code == 200
    assert AuditLog.objects.filter(actor=customer_user, action='PASSWORD_CHANGED').exists()

    # Verify new password authenticates cleanly
    api_client.force_authenticate(user=None)
    login_res = api_client.post(
        '/api/auth/login/',
        {'username': customer_user.username, 'password': 'BrandNewPassword#2026'},
        format='json',
    )
    assert login_res.status_code == 200
