from datetime import date
from decimal import Decimal
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.policies.models import Policy, PolicyHolder


@pytest.fixture
def active_vehicle_policy(db, seeded_catalog, customer_user):
    cust = customer_user.customer_profile
    holder = PolicyHolder.objects.create(
        customer=cust,
        full_name='Maya Rao',
        relationship='ASSET_OWNER',
        vehicle_registration='MH-12-XY-7788',
        vehicle_type='CAR',
    )
    return Policy.objects.create(
        policy_number='POL-TEST-VEH1',
        customer=cust,
        product=seeded_catalog['products']['VEHICLE'],
        policy_holder=holder,
        coverage_amount=Decimal('500000.00'),
        premium_amount=Decimal('12000.00'),
        duration_years=1,
        coverage_tier='COMPREHENSIVE',
        start_date=date.today(),
        end_date=date(date.today().year + 1, date.today().month, min(date.today().day, 28)),
        status=Policy.Status.ACTIVE,
    )


@pytest.mark.django_db
def test_claim_submission_upload_security_fraud_alert_and_admin_review(
    api_client, active_vehicle_policy, customer_user, second_customer_user, admin_user
):
    api_client.force_authenticate(user=customer_user)

    # Reject disallowed .exe upload
    bad_file = SimpleUploadedFile('malware.exe', b'MZ...', content_type='application/x-msdownload')
    bad_claim = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': active_vehicle_policy.id,
            'claim_amount': '20000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Bad file attempt',
            'description': 'Testing extension validation on upload.',
            'documents': bad_file,
        },
        format='multipart',
    )
    assert bad_claim.status_code == 400

    # Valid claim with PDF attachment and high claim-to-coverage ratio (triggers advisory fraud alert)
    pdf_file = SimpleUploadedFile('repair_bill.pdf', b'%PDF-1.4 sample', content_type='application/pdf')
    ok_claim = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': active_vehicle_policy.id,
            'claim_amount': '450000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Major collision claim',
            'description': 'Front bumper and engine assembly collision damage on highway.',
            'documents': pdf_file,
        },
        format='multipart',
    )
    assert ok_claim.status_code == 201
    claim_id = ok_claim.data['id']
    doc_id = ok_claim.data['documents'][0]['id']

    # Second customer cannot download first customer's claim document
    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/claims/documents/{doc_id}/download/').status_code == 403

    # Owner can download document
    api_client.force_authenticate(user=customer_user)
    assert api_client.get(f'/api/claims/documents/{doc_id}/download/').status_code == 200

    # Admin inspects fraud alert and performs human claim review
    api_client.force_authenticate(user=admin_user)
    alerts_res = api_client.get('/api/intelligence/fraud-alerts/')
    assert alerts_res.status_code == 200
    assert alerts_res.data['count'] >= 1
    alert = alerts_res.data['results'][0]
    assert float(alert['fraud_score']) >= 25.0
    assert alert['is_advisory'] is True

    # Customer cannot approve own claim
    api_client.force_authenticate(user=customer_user)
    assert api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Approved', 'admin_remarks': 'Self approval attempt'},
        format='json',
    ).status_code == 403

    # Admin rejects or approves with mandatory remarks
    api_client.force_authenticate(user=admin_user)
    no_remarks = api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Rejected', 'admin_remarks': ''},
        format='json',
    )
    assert no_remarks.status_code == 400

    approve_res = api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Approved', 'admin_remarks': 'Garage estimate verified.', 'approved_amount': '425000.00'},
        format='json',
    )
    assert approve_res.status_code == 200
    assert approve_res.data['status'] == 'Approved'
    assert approve_res.data['approved_amount'] == '425000.00'


@pytest.mark.django_db
def test_ratings_duplicate_prevention_moderation_reports_and_audit_logs(
    api_client, customer_user, admin_user
):
    api_client.force_authenticate(user=customer_user)

    # Submit genuine 1-10 rating
    r1 = api_client.post(
        '/api/analytics/ratings/',
        {'rating': 9, 'feedback': 'Clean FinTech interface and transparent premium breakdown.'},
        format='json',
    )
    assert r1.status_code == 201
    rating_id = r1.data['id']

    # Duplicate rating from same customer is rejected
    r2 = api_client.post(
        '/api/analytics/ratings/',
        {'rating': 10, 'feedback': 'Duplicate review attempt.'},
        format='json',
    )
    assert r2.status_code == 400

    # Summary reflects genuine rating
    summary = api_client.get('/api/analytics/ratings/')
    assert summary.status_code == 200
    assert summary.data['average_rating'] == 9.0
    assert summary.data['total_reviews'] == 1

    # Admin moderates rating, exports CSV report, and checks audit logs
    api_client.force_authenticate(user=admin_user)
    mod = api_client.patch(
        f'/api/analytics/ratings/{rating_id}/moderate/',
        {'is_moderated_hidden': True, 'moderation_reason': 'Test moderation'},
        format='json',
    )
    assert mod.status_code == 200
    assert mod.data['is_moderated_hidden'] is True

    csv_res = api_client.get('/api/analytics/reports/?report_type=policies&export=csv')
    assert csv_res.status_code == 200
    assert 'text/csv' in csv_res['Content-Type']

    audit_res = api_client.get('/api/analytics/audit-logs/')
    assert audit_res.status_code == 200
    assert audit_res.data['count'] >= 1
