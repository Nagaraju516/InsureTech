import pytest
from apps.notifications.services import create_notification


@pytest.mark.django_db
def test_notifications_unread_filter_single_read_and_mark_all_read(api_client, customer_user, second_customer_user):
    n1 = create_notification(customer_user, 'POLICY', 'Policy Created', 'Message 1')
    n2 = create_notification(customer_user, 'PAYMENT', 'Payment Confirmed', 'Message 2')
    other_n = create_notification(second_customer_user, 'POLICY', 'Other User', 'Message 3')

    api_client.force_authenticate(user=customer_user)
    unread_res = api_client.get('/api/notifications/?unread=true')
    assert unread_res.status_code == 200
    assert unread_res.data['count'] == 2

    # Cannot mark another customer's notification
    assert api_client.post(f'/api/notifications/{other_n.id}/read/').status_code == 404

    # Mark single notification read
    mark_one = api_client.post(f'/api/notifications/{n1.id}/read/')
    assert mark_one.status_code == 200
    assert mark_one.data['is_read'] is True

    # Mark remaining unread notifications read
    mark_all = api_client.post('/api/notifications/read-all/')
    assert mark_all.status_code == 200
    assert mark_all.data['marked_read'] == 1
    assert api_client.get('/api/notifications/?unread=true').data['count'] == 0
