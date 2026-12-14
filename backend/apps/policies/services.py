from datetime import date, timedelta
from django.db import transaction
from django.utils import timezone

from apps.analytics.services import log_audit_event
from apps.notifications.models import Notification
from apps.notifications.services import create_notification
from apps.policies.models import Policy


@transaction.atomic
def process_policy_renewals_and_expiries(actor=None, reminder_window_days: int = 30) -> dict:
    """
    1. Marks ACTIVE policies whose end_date < today as EXPIRED.
    2. Emits deduplicated RENEWAL notifications for ACTIVE policies expiring within reminder_window_days.
    """
    today = date.today()
    cutoff = today + timedelta(days=reminder_window_days)
    recent_notif_cutoff = timezone.now() - timedelta(days=7)

    expired_qs = Policy.objects.select_related('customer__user').filter(
        status=Policy.Status.ACTIVE,
        end_date__lt=today,
    )
    expired_count = 0
    for pol in expired_qs:
        pol.status = Policy.Status.EXPIRED
        pol.save(update_fields=['status', 'updated_at'])
        create_notification(
            user=pol.customer.user,
            notification_type='RENEWAL',
            title=f'Policy {pol.policy_number} Expired',
            message=f'Your policy {pol.policy_number} expired on {pol.end_date}. You can renew it from My Policies.',
            link_url='/my-policies',
        )
        log_audit_event(
            actor=actor,
            action='POLICY_AUTO_EXPIRED',
            entity_type='Policy',
            entity_id=pol.id,
            details={'policy_number': pol.policy_number, 'end_date': pol.end_date.isoformat()},
        )
        expired_count += 1

    expiring_qs = Policy.objects.select_related('customer__user').filter(
        status=Policy.Status.ACTIVE,
        end_date__gte=today,
        end_date__lte=cutoff,
    )
    reminded_count = 0
    for pol in expiring_qs:
        title = f'Renewal Reminder: {pol.policy_number}'
        already_sent = Notification.objects.filter(
            user=pol.customer.user,
            notification_type='RENEWAL',
            title=title,
            created_at__gte=recent_notif_cutoff,
        ).exists()
        if not already_sent:
            days_left = (pol.end_date - today).days
            create_notification(
                user=pol.customer.user,
                notification_type='RENEWAL',
                title=title,
                message=(
                    f'Your policy {pol.policy_number} expires in {days_left} day(s) ({pol.end_date}). '
                    f'Renew early to maintain uninterrupted coverage.'
                ),
                link_url='/my-policies',
            )
            reminded_count += 1

    return {
        'expired_marked': expired_count,
        'renewal_reminders_sent': reminded_count,
        'window_days': reminder_window_days,
    }
