import pytest
from apps.notifications.services import create_notification


@pytest.mark.django_db
def test_notification_unread_count_endpoint(api_client, customer_user):
    create_notification(customer_user, 'POLICY', 'Msg 1', 'Body 1')
    create_notification(customer_user, 'CLAIM', 'Msg 2', 'Body 2')

    api_client.force_authenticate(user=customer_user)
    res1 = api_client.get('/api/notifications/unread-count/')
    assert res1.status_code == 200
    assert res1.data['unread_count'] == 2

    api_client.post('/api/notifications/read-all/')
    res2 = api_client.get('/api/notifications/unread-count/')
    assert res2.status_code == 200
    assert res2.data['unread_count'] == 0
