import pytest

from apps.analytics.models import AuditLog


@pytest.mark.security
@pytest.mark.django_db
def test_admin_can_toggle_customer_active_status_and_logs_audit(api_client, customer_user, second_customer_user, admin_user):
    cust_id = customer_user.customer_profile.id

    # Another customer cannot view or patch another customer's record
    api_client.force_authenticate(user=second_customer_user)
    blocked = api_client.patch(f'/api/customers/{cust_id}/', {'is_active': False}, format='json')
    assert blocked.status_code == 403

    # Admin toggles status cleanly
    api_client.force_authenticate(user=admin_user)
    ok = api_client.patch(f'/api/customers/{cust_id}/', {'is_active': False}, format='json')
    assert ok.status_code == 200
    customer_user.refresh_from_db()
    assert customer_user.is_active is False
    assert AuditLog.objects.filter(actor=admin_user, action='ADMIN_CUSTOMER_UPDATED', entity_id=cust_id).exists()
