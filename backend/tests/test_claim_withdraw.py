from datetime import date
from decimal import Decimal
import pytest
from apps.policies.models import Policy, PolicyHolder


@pytest.mark.django_db
def test_claim_withdrawal_lifecycle(api_client, seeded_catalog, customer_user, second_customer_user, admin_user):
    cust = customer_user.customer_profile
    holder = PolicyHolder.objects.create(customer=cust, full_name='Maya Rao', relationship='SELF')
    pol = Policy.objects.create(
        policy_number='POL-WDR-001',
        customer=cust,
        product=seeded_catalog['products']['HEALTH'],
        policy_holder=holder,
        coverage_amount=Decimal('400000.00'),
        premium_amount=Decimal('6000.00'),
        duration_years=1,
        start_date=date.today(),
        end_date=date(date.today().year + 1, 1, 1),
        status=Policy.Status.ACTIVE,
    )

    api_client.force_authenticate(user=customer_user)
    c1 = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': pol.id,
            'claim_amount': '12000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Claim to withdraw',
            'description': 'Filed accidentally with wrong bill date.',
        },
        format='json',
    )
    c1_id = c1.data['id']

    # Other customer cannot withdraw
    api_client.force_authenticate(user=second_customer_user)
    assert api_client.post(f'/api/claims/{c1_id}/withdraw/', {}, format='json').status_code == 404

    # Owner withdraws Submitted claim
    api_client.force_authenticate(user=customer_user)
    w_res = api_client.post(f'/api/claims/{c1_id}/withdraw/', {'reason': 'Duplicate submission'}, format='json')
    assert w_res.status_code == 200
    assert w_res.data['status'] == 'Rejected'

    # Cannot withdraw once Under Review
    c2 = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': pol.id,
            'claim_amount': '18000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Claim under review',
            'description': 'Legitimate inpatient hospitalization bill.',
        },
        format='json',
    )
    c2_id = c2.data['id']

    api_client.force_authenticate(user=admin_user)
    api_client.post(f'/api/claims/admin/{c2_id}/review/', {'status': 'Under Review', 'admin_remarks': 'Checking'}, format='json')

    api_client.force_authenticate(user=customer_user)
    assert api_client.post(f'/api/claims/{c2_id}/withdraw/', {}, format='json').status_code == 400
