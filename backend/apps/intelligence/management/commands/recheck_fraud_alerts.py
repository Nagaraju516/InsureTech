from django.core.management.base import BaseCommand
from apps.claims.models import Claim
from apps.intelligence.services import evaluate_and_store_fraud_alert


class Command(BaseCommand):
    help = 'Re-evaluate open/submitted claims with the local advisory fraud detection engine.'

    def handle(self, *args, **options):
        pending_claims = Claim.objects.filter(
            status__in=[Claim.Status.SUBMITTED, Claim.Status.UNDER_REVIEW, Claim.Status.ADDITIONAL_INFO]
        )
        processed = 0
        for claim in pending_claims:
            if not claim.fraud_alerts.exists():
                evaluate_and_store_fraud_alert(claim)
                processed += 1
        self.stdout.write(self.style.SUCCESS(f'Fraud re-evaluation finished. New alerts evaluated: {processed}.'))
