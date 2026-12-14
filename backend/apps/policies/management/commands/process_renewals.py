from django.core.management.base import BaseCommand
from apps.policies.services import process_policy_renewals_and_expiries


class Command(BaseCommand):
    help = 'Mark expired policies and issue renewal reminders for policies expiring within 30 days.'

    def handle(self, *args, **options):
        summary = process_policy_renewals_and_expiries()
        self.stdout.write(
            self.style.SUCCESS(
                f"Processed renewals: {summary['expired_marked']} expired, "
                f"{summary['renewal_reminders_sent']} reminder(s) sent."
            )
        )
