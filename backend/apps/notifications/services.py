from django.contrib.auth import get_user_model
from apps.notifications.models import Notification


def create_notification(user, notification_type: str, title: str, message: str, link_url: str = '') -> Notification:
    return Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        link_url=link_url,
    )


def notify_admins(notification_type: str, title: str, message: str, link_url: str = '') -> None:
    User = get_user_model()
    admins = User.objects.filter(role=User.Role.ADMIN, is_active=True)
    Notification.objects.bulk_create(
        [
            Notification(
                user=admin_user,
                notification_type=notification_type,
                title=title,
                message=message,
                link_url=link_url,
            )
            for admin_user in admins
        ]
    )
