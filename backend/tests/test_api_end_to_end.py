from datetime import date, timedelta
from decimal import Decimal
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory, InsuranceProduct
from apps.intelligence.models import FraudAlert, RiskAssessment
from apps.policies.models import Policy


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def seeded_catalog(db):
    health = InsuranceCategory.objects.create(
        code='HEALTH',
        name='Health Insurance',
        description='Health plans',
        eligibility_summary='18-75 yrs',
        claim_requirements_summary='Hospital bills',
    )
    life = InsuranceCategory.objects.create(
        code='LIFE',
        name='Life Insurance',
        description='Life plans',
        eligibility_summary='18-65 yrs',
        claim_requirements_summary='Nominee proof',
    )
    vehicle = InsuranceCategory.objects.create(
        code='VEHICLE',
        name='Vehicle Insurance',
        description='Vehicle plans',
        eligibility_summary='Valid registration',
        claim_requirements_summary='RC & repair estimate',
    )
    prop = InsuranceCategory.objects.create(
        code='PROPERTY',
        name='Property Insurance',
        description='Property plans',
        eligibility_summary='Address & valuation',
        claim_requirements_summary='Damage photos',
    )

    p_health = InsuranceProduct.objects.create(
        category=health,
        product_code='TST-HLT-01',
        name='Test Health Individual',
        sub_type='Individual Health',
        summary='Hospital cover',
        coverage_details=['Hospitalization'],
        exclusions=['Cosmetic'],
        eligibility_rules={'min_age': 18, 'max_age': 75},
        min_coverage_amount=Decimal('100000'),
        max_coverage_amount=Decimal('2000000'),
        base_rate_percent=Decimal('1.80'),
        min_duration_years=1,
        max_duration_years=5,
    )
    p_life = InsuranceProduct.objects.create(
        category=life,
        product_code='TST-LIF-01',
        name='Test Term Life',
        sub_type='Term Life',
        summary='Term cover',
        coverage_details=['Sum assured'],
        exclusions=['Fraud'],
        eligibility_rules={'min_age': 18, 'max_age': 65},
        min_coverage_amount=Decimal('200000'),
        max_coverage_amount=Decimal('10000000'),
        base_rate_percent=Decimal('0.60'),
        min_duration_years=5,
        max_duration_years=30,
    )
    p_vehicle = InsuranceProduct.objects.create(
        category=vehicle,
        product_code='TST-VEH-01',
        name='Test Car Shield',
        sub_type='Car Insurance',
        summary='Car cover',
        coverage_details=['Accident & Third-Party'],
        exclusions=['Unlicensed driving'],
        eligibility_rules={'min_age': 18, 'max_age': 80},
        min_coverage_amount=Decimal('100000'),
        max_coverage_amount=Decimal('3000000'),
        base_rate_percent=Decimal('2.40'),
        min_duration_years=1,
        max_duration_years=3,
    )
    p_prop = InsuranceProduct.objects.create(
        category=prop,
        product_code='TST-PRP-01',
        name='Test Home Guard',
        sub_type='Home Insurance',
        summary='Fire & flood cover',
        coverage_details=['Fire & Natural Disasters'],
        exclusions=['Neglect'],
        eligibility_rules={'min_age': 18, 'max_age': 85},
        min_coverage_amount=Decimal('300000'),
        max_coverage_amount=Decimal('10000000'),
        base_rate_percent=Decimal('0.45'),
        min_duration_years=1,
        max_duration_years=10,
    )
    return {'health': p_health, 'life': p_life, 'vehicle': p_vehicle, 'property': p_prop}


@pytest.fixture
def admin_user(db):
    user = User.objects.create_user(
        username='admin_test',
        email='admin_test@insuretech.local',
        password='StrongAdminPass#2026',
        first_name='Admin',
        last_name='Tester',
        role=User.Role.ADMIN,
    )
    return user


@pytest.fixture
def customer_user(db):
    user = User.objects.create_user(
        username='cust_test',
        email='cust_test@insuretech.local',
        password='StrongCustPass#2026',
        first_name='Customer',
        last_name='Tester',
        role=User.Role.CUSTOMER,
    )
    Customer.objects.create(user=user, date_of_birth=date(1994, 4, 10), city='Pune')
    return user


@pytest.mark.django_db
def test_registration_login_and_local_password_reset(api_client):
    reg_res = api_client.post(
        '/api/auth/register/',
        {
            'username': 'new_cust',
            'email': 'new_cust@insuretech.local',
            'first_name': 'Neha',
            'last_name': 'Verma',
            'password': 'ValidPassword#123',
            'confirm_password': 'ValidPassword#123',
        },
        format='json',
    )
    assert reg_res.status_code == 201
    assert 'access' in reg_res.data
    assert reg_res.data['user']['role'] == 'CUSTOMER'

    # Local password reset demo workflow
    req_res = api_client.post('/api/auth/password-reset/request/', {'email': 'new_cust@insuretech.local'}, format='json')
    assert req_res.status_code == 200
    token = req_res.data['demo_reset_token']
    assert token

    conf_res = api_client.post(
        '/api/auth/password-reset/confirm/',
        {
            'token': token,
            'new_password': 'UpdatedPassword#456',
            'confirm_password': 'UpdatedPassword#456',
        },
        format='json',
    )
    assert conf_res.status_code == 200

    login_res = api_client.post(
        '/api/auth/login/',
        {'username': 'new_cust', 'password': 'UpdatedPassword#456'},
        format='json',
    )
    assert login_res.status_code == 200


@pytest.mark.django_db
def test_rbac_blocks_customer_from_admin_endpoints(api_client, customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)

    assert api_client.get('/api/analytics/dashboard/').status_code == 403
    assert api_client.get('/api/customers/').status_code == 403
    assert api_client.get('/api/intelligence/fraud-alerts/').status_code == 403
    assert api_client.post(
        '/api/insurance/products/',
        {'product_code': 'UNAUTH-01', 'name': 'Hack Plan'},
        format='json',
    ).status_code == 403


@pytest.mark.django_db
def test_all_four_categories_premium_calculator_and_purchase_flow(api_client, customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)

    # 1. Calculate illustrative premiums for all 4 categories
    for cat in ('HEALTH', 'LIFE', 'VEHICLE', 'PROPERTY'):
        res = api_client.post(
            '/api/premiums/calculate/',
            {
                'category_code': cat,
                'customer_age': 34,
                'coverage_amount': 500000,
                'duration_years': 3 if cat != 'LIFE' else 5,
                'vehicle_type': 'CAR',
                'property_value': 1200000,
            },
            format='json',
        )
        assert res.status_code == 200
        assert res.data['is_illustrative'] is True
        assert Decimal(res.data['final_premium']) > 0

    # 2. Vehicle purchase requires vehicle_registration
    bad_veh = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': seeded_catalog['vehicle'].id,
            'coverage_amount': 500000,
            'duration_years': 1,
            'holder_full_name': 'Customer Tester',
            'vehicle_registration': '',
        },
        format='json',
    )
    assert bad_veh.status_code == 400

    # 3. Valid Health policy purchase creates PENDING_PAYMENT policy + RiskAssessment
    buy_res = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': seeded_catalog['health'].id,
            'coverage_amount': 500000,
            'duration_years': 1,
            'holder_full_name': 'Customer Tester',
            'family_members_count': 2,
        },
        format='json',
    )
    assert buy_res.status_code == 201
    policy_id = buy_res.data['id']
    assert buy_res.data['status'] == 'PENDING_PAYMENT'
    assert RiskAssessment.objects.filter(policy_id=policy_id).exists()

    # 4. Simulated payment failure leaves policy PENDING_PAYMENT
    fail_pay = api_client.post(
        '/api/payments/simulate/',
        {
            'policy_id': policy_id,
            'payment_method': 'SIMULATED_GATEWAY',
            'simulate_outcome': 'FAILED',
            'failure_reason': 'Test decline',
        },
        format='json',
    )
    assert fail_pay.status_code in (201, 402)
    assert fail_pay.data['status'] == 'FAILED'
    assert Policy.objects.get(pk=policy_id).status == 'PENDING_PAYMENT'

    # 5. Simulated payment success activates policy and issues receipt
    ok_pay = api_client.post(
        '/api/payments/simulate/',
        {
            'policy_id': policy_id,
            'payment_method': 'SIMULATED_UPI',
            'simulate_outcome': 'SUCCESS',
        },
        format='json',
    )
    assert ok_pay.status_code == 201
    assert ok_pay.data['status'] == 'SUCCESS'
    assert Policy.objects.get(pk=policy_id).status == 'ACTIVE'

    rcpt = api_client.get(f"/api/payments/{ok_pay.data['id']}/receipt/")
    assert rcpt.status_code == 200
    assert rcpt.data['receipt']['transaction_reference'] == ok_pay.data['transaction_reference']


@pytest.mark.django_db
def test_claim_workflow_document_validation_fraud_alert_and_admin_review(api_client, customer_user, admin_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)

    buy_res = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': seeded_catalog['property'].id,
            'coverage_amount': 600000,
            'duration_years': 1,
            'holder_full_name': 'Customer Tester',
            'property_address': '101 Lake View Road',
            'property_value': 1000000,
        },
        format='json',
    )
    assert buy_res.status_code == 201
    policy_id = buy_res.data['id']

    api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_GATEWAY', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )

    # Submit high-ratio early claim to trigger advisory FraudAlert
    claim_res = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': policy_id,
            'claim_amount': 580000,
            'incident_date': date.today().isoformat(),
            'title': 'Kitchen Fire Damage',
            'description': 'Sudden electrical short-circuit caused fire damage in kitchen.',
        },
        format='json',
    )
    assert claim_res.status_code == 201
    claim_id = claim_res.data['id']
    assert FraudAlert.objects.filter(claim_id=claim_id).exists()
    alert = FraudAlert.objects.get(claim_id=claim_id)
    assert alert.is_advisory is True
    assert float(alert.fraud_score) > 0

    # Reject disallowed .exe upload
    bad_file = SimpleUploadedFile('malware.exe', b'MZ...', content_type='application/octet-stream')
    bad_up = api_client.post(f'/api/claims/{claim_id}/documents/', {'file': bad_file}, format='multipart')
    assert bad_up.status_code == 400

    # Accept valid .pdf upload
    good_file = SimpleUploadedFile('invoice.pdf', b'%PDF-1.4 test content', content_type='application/pdf')
    good_up = api_client.post(f'/api/claims/{claim_id}/documents/', {'file': good_file}, format='multipart')
    assert good_up.status_code == 201
    doc_id = good_up.data['id']

    # Unrelated customer cannot download document
    other_user = User.objects.create_user(
        username='other_cust',
        email='other@insuretech.local',
        password='OtherPassword#2026',
        role=User.Role.CUSTOMER,
    )
    api_client.force_authenticate(user=other_user)
    assert api_client.get(f'/api/claims/documents/{doc_id}/download/').status_code == 403

    # Admin reviews claim (reject without remarks fails; approve succeeds)
    api_client.force_authenticate(user=admin_user)
    bad_rev = api_client.patch(
        f'/api/claims/{claim_id}/review/',
        {'status': 'Rejected', 'admin_remarks': ''},
        format='json',
    )
    assert bad_rev.status_code == 400

    ok_rev = api_client.patch(
        f'/api/claims/{claim_id}/review/',
        {'status': 'Approved', 'approved_amount': 450000, 'admin_remarks': 'Verified inspection report.'},
        format='json',
    )
    assert ok_rev.status_code == 200
    assert ok_rev.data['status'] == 'Approved'


@pytest.mark.django_db
def test_ratings_duplicate_prevention_and_admin_analytics_reports(api_client, customer_user, admin_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)

    r1 = api_client.post(
        '/api/analytics/ratings/',
        {'reviewable_type': 'PLATFORM', 'reviewable_id': 0, 'rating': 9, 'feedback': 'Clean FinTech UI'},
        format='json',
    )
    assert r1.status_code == 201

    # Duplicate rating blocked
    r2 = api_client.post(
        '/api/analytics/ratings/',
        {'reviewable_type': 'PLATFORM', 'reviewable_id': 0, 'rating': 8, 'feedback': 'Duplicate'},
        format='json',
    )
    assert r2.status_code == 400

    # Admin analytics, CSV report, audit logs
    api_client.force_authenticate(user=admin_user)
    dash = api_client.get('/api/analytics/dashboard/')
    assert dash.status_code == 200
    assert dash.data['kpis']['total_reviews'] == 1
    assert dash.data['kpis']['average_rating'] == 9.0

    csv_rep = api_client.get('/api/analytics/reports/', {'report_type': 'policies', 'export': 'csv'})
    assert csv_rep.status_code == 200
    assert 'text/csv' in csv_rep['Content-Type']

    logs = api_client.get('/api/analytics/audit-logs/')
    assert logs.status_code == 200
