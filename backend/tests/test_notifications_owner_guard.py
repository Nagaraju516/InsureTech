import pytest

from apps.notifications.services import create_notification


@pytest.mark.security
@pytest.mark.django_db
def test_notification_mark_read_isolation_and_read_all_reset(api_client, customer_user, second_customer_user):
    n1 = create_notification(user=customer_user, notification_type='CLAIM', title='Claim Update', message='Msg 1')
    create_notification(user=customer_user, notification_type='RENEWAL', title='Renew Soon', message='Msg 2')

    # Another user cannot mark customer_user's notification as read
    api_client.force_authenticate(user=second_customer_user)
    blocked = api_client.post(f'/api/notifications/{n1.id}/read/', {}, format='json')
    assert blocked.status_code == 404

    api_client.force_authenticate(user=customer_user)
    assert api_client.get('/api/notifications/unread-count/').data['unread_count'] == 2

    read_one = api_client.post(f'/api/notifications/{n1.id}/read/', {}, format='json')
    assert read_one.status_code == 200
    assert read_one.data['is_read'] is True
    assert api_client.get('/api/notifications/unread-count/').data['unread_count'] == 1

    read_all = api_client.post('/api/notifications/read-all/', {}, format='json')
    assert read_all.status_code == 200
    assert read_all.data['marked_read'] == 1
    assert api_client.get('/api/notifications/unread-count/').data['unread_count'] == 0
