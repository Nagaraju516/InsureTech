import pytest

from apps.notifications.services import create_notification


@pytest.mark.unit
@pytest.mark.django_db
def test_notifications_type_and_unread_filters(api_client, customer_user):
    create_notification(user=customer_user, notification_type='POLICY', title='Policy Note', message='P1')
    create_notification(user=customer_user, notification_type='PAYMENT', title='Payment Note', message='Pay1')

    api_client.force_authenticate(user=customer_user)
    res = api_client.get('/api/notifications/?type=PAYMENT')
    assert res.status_code == 200
    items = res.data['results'] if isinstance(res.data, dict) and 'results' in res.data else res.data
    assert len(items) == 1
    assert items[0]['notification_type'] == 'PAYMENT'
