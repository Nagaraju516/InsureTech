from datetime import date
from decimal import Decimal
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.policies.models import Policy, PolicyHolder


@pytest.mark.django_db
def test_claim_upload_size_limit_pending_policy_and_timeline(
    api_client, seeded_catalog, customer_user, second_customer_user, admin_user
):
    api_client.force_authenticate(user=customer_user)
    cust = customer_user.customer_profile
    prod = seeded_catalog['products']['HEALTH']
    holder = PolicyHolder.objects.create(customer=cust, full_name='Maya Rao', relationship='SELF')

    pending_pol = Policy.objects.create(
        policy_number='POL-PEND-999',
        customer=cust,
        product=prod,
        policy_holder=holder,
        coverage_amount=Decimal('300000.00'),
        premium_amount=Decimal('5000.00'),
        duration_years=1,
        start_date=date.today(),
        end_date=date(date.today().year + 1, 1, 1),
        status=Policy.Status.PENDING_PAYMENT,
    )

    # Cannot submit claim against PENDING_PAYMENT policy
    assert api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': pending_pol.id,
            'claim_amount': '10000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Blocked pending claim',
            'description': 'Should fail because policy is not active yet.',
        },
        format='json',
    ).status_code == 400

    active_pol = Policy.objects.create(
        policy_number='POL-ACT-999',
        customer=cust,
        product=prod,
        policy_holder=holder,
        coverage_amount=Decimal('300000.00'),
        premium_amount=Decimal('5000.00'),
        duration_years=1,
        start_date=date.today(),
        end_date=date(date.today().year + 1, 1, 1),
        status=Policy.Status.ACTIVE,
    )

    # Reject oversized file > 5 MB
    oversized = SimpleUploadedFile('huge.pdf', b'0' * (5 * 1024 * 1024 + 64), content_type='application/pdf')
    assert api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': active_pol.id,
            'claim_amount': '15000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Oversized upload',
            'description': 'Testing 5MB file size limit enforcement.',
            'documents': oversized,
        },
        format='multipart',
    ).status_code == 400

    # Valid claim records ClaimStatusHistory and timeline endpoint
    ok_claim = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': active_pol.id,
            'claim_amount': '15000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Hospital diagnostics claim',
            'description': 'Inpatient diagnostic panel and physician consultation.',
        },
        format='json',
    )
    assert ok_claim.status_code == 201
    claim_id = ok_claim.data['id']

    api_client.force_authenticate(user=admin_user)
    rev = api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Under Review', 'admin_remarks': 'Assigned to medical desk.'},
        format='json',
    )
    assert rev.status_code == 200

    # Owner can inspect timeline with 2 entries; second customer gets 403
    api_client.force_authenticate(user=customer_user)
    tl = api_client.get(f'/api/claims/{claim_id}/timeline/')
    assert tl.status_code == 200
    assert len(tl.data['timeline']) == 2
    assert tl.data['timeline'][0]['status'] == 'Submitted'
    assert tl.data['timeline'][1]['status'] == 'Under Review'

    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/claims/{claim_id}/timeline/').status_code == 403
