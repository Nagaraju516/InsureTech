from datetime import date, timedelta
from decimal import Decimal
from io import StringIO
import pytest
from django.core.management import call_command

from apps.claims.models import Claim
from apps.intelligence.models import FraudAlert
from apps.policies.models import Policy, PolicyHolder


@pytest.mark.ai
@pytest.mark.django_db
def test_recheck_fraud_alerts_command_evaluates_unscored_open_claims(customer_user, seeded_catalog):
    customer = customer_user.customer_profile
    prod = seeded_catalog['products']['HEALTH']
    holder = PolicyHolder.objects.create(customer=customer, full_name='Maya Rao')
    policy = Policy.objects.create(
        policy_number='POL-RECHK-01',
        customer=customer,
        product=prod,
        policy_holder=holder,
        coverage_amount=Decimal('500000.00'),
        premium_amount=Decimal('9000.00'),
        duration_years=1,
        start_date=date.today() - timedelta(days=5),
        end_date=date.today() + timedelta(days=360),
        status=Policy.Status.ACTIVE,
    )
    claim = Claim.objects.create(
        claim_reference='CLM-RECHK-01',
        customer=customer,
        policy=policy,
        claim_amount=Decimal('450000.00'),
        incident_date=date.today(),
        title='High early claim',
        description='Hospitalization shortly after inception.',
        status=Claim.Status.SUBMITTED,
    )
    assert not FraudAlert.objects.filter(claim=claim).exists()

    out = StringIO()
    call_command('recheck_fraud_alerts', stdout=out)
    assert 'New alerts evaluated: 1.' in out.getvalue()
    assert FraudAlert.objects.filter(claim=claim).exists()

    # Running a second time is idempotent
    out2 = StringIO()
    call_command('recheck_fraud_alerts', stdout=out2)
    assert 'New alerts evaluated: 0.' in out2.getvalue()
