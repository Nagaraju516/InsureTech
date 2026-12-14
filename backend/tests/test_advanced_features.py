from datetime import date, timedelta
from decimal import Decimal
import pytest

from apps.policies.models import Policy, PolicyHolder


@pytest.mark.django_db
def test_ai_model_metrics_and_what_if_simulator(api_client, customer_user, admin_user):
    # What-if simulator accessible publicly/authenticated
    wif = api_client.post(
        '/api/intelligence/risk/what-if/',
        {
            'category_code': 'HEALTH',
            'age': 58,
            'coverage_amount': 2000000,
            'duration_years': 10,
            'smoker': True,
            'pre_existing_conditions': True,
        },
        format='json',
    )
    assert wif.status_code == 200
    assert wif.data['baseline']['risk_score'] >= wif.data['mitigated']['risk_score']
    assert wif.data['risk_score_reduction'] >= 0

    # Customer blocked from admin model metrics
    api_client.force_authenticate(user=customer_user)
    assert api_client.get('/api/intelligence/models/metrics/').status_code == 403

    # Admin retrieves holdout metrics
    api_client.force_authenticate(user=admin_user)
    metrics_res = api_client.get('/api/intelligence/models/metrics/')
    assert metrics_res.status_code == 200
    assert 'risk_assessment_metrics' in metrics_res.data
    assert 'fraud_detection_metrics' in metrics_res.data
    assert 'mae' in metrics_res.data['risk_assessment_metrics']
    assert 'f1_score' in metrics_res.data['fraud_detection_metrics']


@pytest.mark.django_db
def test_pdf_certificate_receipt_cancel_and_renewal_sweep(
    api_client, seeded_catalog, customer_user, second_customer_user, admin_user
):
    api_client.force_authenticate(user=customer_user)
    prod = seeded_catalog['products']['HEALTH']

    # Purchase policy -> PENDING_PAYMENT
    pur = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod.id, 'coverage_amount': '500000.00', 'duration_years': 1},
        format='json',
    )
    assert pur.status_code == 201
    pol_id = pur.data['id']

    # Download PDF certificate (owner allowed, second customer forbidden)
    cert_res = api_client.get(f'/api/policies/{pol_id}/certificate/')
    assert cert_res.status_code == 200
    assert cert_res['Content-Type'] == 'application/pdf'
    assert b'%PDF' in b''.join(cert_res.streaming_content)[:20]

    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/policies/{pol_id}/certificate/').status_code == 403

    # Pay simulated premium -> ACTIVE + PDF receipt
    api_client.force_authenticate(user=customer_user)
    pay = api_client.post(
        '/api/payments/simulate/',
        {'policy_id': pol_id, 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    assert pay.status_code == 201
    pay_id = pay.data['id']

    rcpt_pdf = api_client.get(f'/api/payments/{pay_id}/receipt-pdf/')
    assert rcpt_pdf.status_code == 200
    assert rcpt_pdf['Content-Type'] == 'application/pdf'
    assert b'%PDF' in b''.join(rcpt_pdf.streaming_content)[:20]

    # Customer cannot cancel an ACTIVE policy
    assert api_client.post(f'/api/policies/{pol_id}/cancel/', {'reason': 'Changed mind'}, format='json').status_code == 400

    # Create an expiring policy and an already-expired active policy for renewal sweep
    cust = customer_user.customer_profile
    holder = PolicyHolder.objects.create(customer=cust, full_name='Maya Rao', relationship='SELF')
    past_pol = Policy.objects.create(
        policy_number='POL-PAST-001',
        customer=cust,
        product=prod,
        policy_holder=holder,
        coverage_amount=Decimal('200000.00'),
        premium_amount=Decimal('4000.00'),
        duration_years=1,
        start_date=date.today() - timedelta(days=400),
        end_date=date.today() - timedelta(days=5),
        status=Policy.Status.ACTIVE,
    )
    soon_pol = Policy.objects.create(
        policy_number='POL-SOON-002',
        customer=cust,
        product=prod,
        policy_holder=holder,
        coverage_amount=Decimal('200000.00'),
        premium_amount=Decimal('4000.00'),
        duration_years=1,
        start_date=date.today() - timedelta(days=350),
        end_date=date.today() + timedelta(days=10),
        status=Policy.Status.ACTIVE,
    )

    api_client.force_authenticate(user=admin_user)
    sweep = api_client.post('/api/policies/admin/check-renewals/', {'window_days': 30}, format='json')
    assert sweep.status_code == 200
    assert sweep.data['expired_marked'] >= 1
    assert sweep.data['renewal_reminders_sent'] >= 1

    past_pol.refresh_from_db()
    assert past_pol.status == Policy.Status.EXPIRED

    # Trends analytics endpoint
    trends = api_client.get('/api/analytics/trends/')
    assert trends.status_code == 200
    assert 'monthly_payments' in trends.data
    assert 'fraud_severity_breakdown' in trends.data
    assert 'local_model_metrics' in trends.data

    # Product-specific rating isolated from platform rating
    api_client.force_authenticate(user=customer_user)
    prod_rating = api_client.post(
        '/api/analytics/ratings/',
        {'reviewable_type': 'PRODUCT', 'reviewable_id': prod.id, 'rating': 8, 'feedback': 'Solid health plan coverage.'},
        format='json',
    )
    assert prod_rating.status_code == 201
    plat_summary = api_client.get('/api/analytics/ratings/?reviewable_type=PLATFORM&reviewable_id=0')
    assert plat_summary.data['total_reviews'] == 0
