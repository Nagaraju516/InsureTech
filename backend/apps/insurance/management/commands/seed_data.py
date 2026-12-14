from datetime import date, timedelta
from decimal import Decimal
import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from ai_engine.training.train_models import train_all_local_models
from apps.claims.models import Claim
from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory, InsuranceProduct
from apps.intelligence.services import evaluate_and_save_risk_assessment, evaluate_claim_fraud_and_alert
from apps.notifications.services import create_notification
from apps.payments.models import Payment
from apps.policies.models import Policy, PolicyHolder

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed synthetic InsureTech categories, products, demo users, policies, payments, and claims.'

    @transaction.atomic
    def handle(self, *args, **options):
        train_all_local_models()

        admin_pw = os.environ.get('SEED_ADMIN_PASSWORD', 'InsureAdmin#2026')
        cust_pw = os.environ.get('SEED_CUSTOMER_PASSWORD', 'InsureUser#2026')

        admin_user, created_admin = User.objects.get_or_create(
            username='admin_demo',
            defaults={
                'email': 'admin@insuretech.local',
                'first_name': 'Aarav',
                'last_name': 'Mehta',
                'role': User.Role.ADMIN,
                'is_staff': True,
            },
        )
        if created_admin:
            admin_user.set_password(admin_pw)
            admin_user.save()

        customer_user, created_cust = User.objects.get_or_create(
            username='customer_demo',
            defaults={
                'email': 'customer@insuretech.local',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'role': User.Role.CUSTOMER,
            },
        )
        if created_cust:
            customer_user.set_password(cust_pw)
            customer_user.save()

        customer, _ = Customer.objects.get_or_create(
            user=customer_user,
            defaults={
                'phone': '+91-9800000001',
                'date_of_birth': date(1993, 5, 14),
                'address_line1': '42 FinTech Avenue',
                'city': 'Bengaluru',
                'state': 'Karnataka',
                'postal_code': '560001',
                'occupation': 'Software Engineer',
                'emergency_contact': '+91-9800000002',
            },
        )

        categories_data = [
            {
                'code': InsuranceCategory.Code.HEALTH,
                'name': 'Health Insurance',
                'description': 'Individual and family hospitalization, medical expense, and preventive care plans.',
                'eligibility_summary': 'Adults aged 18–75; family floaters cover spouse and dependent children.',
                'claim_requirements_summary': 'Hospital discharge summary, itemized medical bills, diagnostic reports.',
            },
            {
                'code': InsuranceCategory.Code.LIFE,
                'name': 'Life Insurance',
                'description': 'Term life protection plans with flexible policy durations and nominee management.',
                'eligibility_summary': 'Individuals aged 18–65 with declared nominee details.',
                'claim_requirements_summary': 'Policy certificate, nominee identity proof, official claim statement.',
            },
            {
                'code': InsuranceCategory.Code.VEHICLE,
                'name': 'Vehicle Insurance',
                'description': 'Third-party liability and comprehensive protection for cars and two-wheelers.',
                'eligibility_summary': 'Valid vehicle registration number required for private cars and two-wheelers.',
                'claim_requirements_summary': 'Registration copy, repair estimate, incident photos, and accident report.',
            },
            {
                'code': InsuranceCategory.Code.PROPERTY,
                'name': 'Property Insurance',
                'description': 'Home and building protection against fire, theft, and natural disasters.',
                'eligibility_summary': 'Residential owners or tenants with declared property address and valuation.',
                'claim_requirements_summary': 'Property ownership/lease proof, damage inspection photos, repair invoice.',
            },
        ]

        cat_map = {}
        for item in categories_data:
            cat, _ = InsuranceCategory.objects.update_or_create(code=item['code'], defaults=item)
            cat_map[item['code']] = cat

        products_data = [
            {
                'category': cat_map['HEALTH'],
                'product_code': 'HLT-IND-01',
                'name': 'CareShield Individual Health',
                'sub_type': 'Individual Health Insurance',
                'summary': 'Comprehensive individual hospitalization, day-care procedures, and diagnostics coverage.',
                'coverage_details': [
                    'In-patient hospitalization & ICU cover',
                    'Pre & post-hospitalization expenses (30/60 days)',
                    'Annual preventive health check-up',
                ],
                'exclusions': [
                    'Cosmetic or aesthetic procedures',
                    'Self-inflicted injuries',
                    'Initial 30-day waiting period (illustrative)',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 75, 'supports_family': False},
                'min_coverage_amount': Decimal('100000.00'),
                'max_coverage_amount': Decimal('2500000.00'),
                'base_rate_percent': Decimal('1.7500'),
                'min_duration_years': 1,
                'max_duration_years': 5,
            },
            {
                'category': cat_map['HEALTH'],
                'product_code': 'HLT-FAM-02',
                'name': 'CareShield Family Floater',
                'sub_type': 'Family Health Insurance',
                'summary': 'Shared medical expense & hospitalization sum insured for the whole family.',
                'coverage_details': [
                    'Covers self, spouse, and up to 4 dependents',
                    'Cashless network hospitalization illustration',
                    'Ambulance and emergency room support',
                ],
                'exclusions': [
                    'Experimental unapproved treatments',
                    'Non-medical consumables',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 70, 'supports_family': True},
                'min_coverage_amount': Decimal('300000.00'),
                'max_coverage_amount': Decimal('5000000.00'),
                'base_rate_percent': Decimal('2.1000'),
                'min_duration_years': 1,
                'max_duration_years': 5,
            },
            {
                'category': cat_map['LIFE'],
                'product_code': 'LIF-TRM-01',
                'name': 'PrimeTerm Life Protect',
                'sub_type': 'Term Life Insurance',
                'summary': 'High-value pure term life cover ensuring financial security for your nominated beneficiaries.',
                'coverage_details': [
                    '100% sum assured payout to registered nominee',
                    'Flexible policy terms from 5 to 30 years',
                    'Accidental death supplementary rider option',
                ],
                'exclusions': [
                    'Non-disclosure of critical medical history',
                    'Hazardous unapproved aviation activities',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 65, 'requires_nominee': True},
                'min_coverage_amount': Decimal('500000.00'),
                'max_coverage_amount': Decimal('20000000.00'),
                'base_rate_percent': Decimal('0.6000'),
                'min_duration_years': 5,
                'max_duration_years': 30,
            },
            {
                'category': cat_map['LIFE'],
                'product_code': 'LIF-TRM-02',
                'name': 'SecureHorizon Family Term',
                'sub_type': 'Term Life Insurance',
                'summary': 'Structured term protection with multi-beneficiary nomination and level premiums.',
                'coverage_details': [
                    'Level illustrative premium across duration',
                    'Terminal illness advance benefit illustration',
                    'Dedicated nominee record management',
                ],
                'exclusions': [
                    'Policy lapse due to unpaid renewal',
                    'Fraudulent declaration at application',
                ],
                'eligibility_rules': {'min_age': 21, 'max_age': 60, 'requires_nominee': True},
                'min_coverage_amount': Decimal('1000000.00'),
                'max_coverage_amount': Decimal('25000000.00'),
                'base_rate_percent': Decimal('0.7200'),
                'min_duration_years': 5,
                'max_duration_years': 35,
            },
            {
                'category': cat_map['VEHICLE'],
                'product_code': 'VEH-CAR-01',
                'name': 'DriveSafe Car Shield',
                'sub_type': 'Car Insurance',
                'summary': 'Comprehensive and third-party accident protection tailored for private four-wheelers.',
                'coverage_details': [
                    'Third-party bodily injury & property liability',
                    'Own-damage collision, theft & weather cover (Comprehensive)',
                    '24x7 roadside breakdown illustration',
                ],
                'exclusions': [
                    'Driving without a valid license',
                    'Normal mechanical wear and tear',
                    'Consequential engine damage after flood driving',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 80, 'vehicle_type': 'CAR'},
                'min_coverage_amount': Decimal('150000.00'),
                'max_coverage_amount': Decimal('5000000.00'),
                'base_rate_percent': Decimal('2.4500'),
                'min_duration_years': 1,
                'max_duration_years': 3,
            },
            {
                'category': cat_map['VEHICLE'],
                'product_code': 'VEH-2W-02',
                'name': 'RideGuard Two-Wheeler',
                'sub_type': 'Two-Wheeler Insurance',
                'summary': 'Affordable third-party and comprehensive protection for scooters and motorcycles.',
                'coverage_details': [
                    'Statutory third-party liability protection',
                    'Accident & theft protection under Comprehensive tier',
                    'Personal accident owner-driver cover',
                ],
                'exclusions': [
                    'Racing or speed-testing usage',
                    'Unregistered vehicle modifications',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 75, 'vehicle_type': 'TWO_WHEELER'},
                'min_coverage_amount': Decimal('25000.00'),
                'max_coverage_amount': Decimal('500000.00'),
                'base_rate_percent': Decimal('1.9500'),
                'min_duration_years': 1,
                'max_duration_years': 5,
            },
            {
                'category': cat_map['PROPERTY'],
                'product_code': 'PRP-HOM-01',
                'name': 'HomeGuard Fire & Disaster',
                'sub_type': 'Home Insurance',
                'summary': 'Protects residential structures and household contents against fire and natural perils.',
                'coverage_details': [
                    'Fire, lightning, explosion, and storm protection',
                    'Flood and earthquake natural disaster coverage',
                    'Household contents & appliance damage cover',
                ],
                'exclusions': [
                    'War or nuclear perils',
                    'Intentional damage or gross neglect',
                    'Unoccupied property beyond 60 consecutive days',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 85, 'requires_property_address': True},
                'min_coverage_amount': Decimal('500000.00'),
                'max_coverage_amount': Decimal('20000000.00'),
                'base_rate_percent': Decimal('0.4200'),
                'min_duration_years': 1,
                'max_duration_years': 10,
            },
            {
                'category': cat_map['PROPERTY'],
                'product_code': 'PRP-BLD-02',
                'name': 'StructureShield Building Plan',
                'sub_type': 'Building Protection',
                'summary': 'Structural protection for apartments, independent villas, and residential buildings.',
                'coverage_details': [
                    'Rebuilding cost coverage for structural damage',
                    'Temporary accommodation allowance after major peril',
                    'Fire suppression & electrical surge cover',
                ],
                'exclusions': [
                    'Pre-existing structural cracks',
                    'Illegal unauthorized construction',
                ],
                'eligibility_rules': {'min_age': 18, 'max_age': 85, 'requires_property_address': True},
                'min_duration_years': 1,
                'max_duration_years': 15,
                'min_coverage_amount': Decimal('1000000.00'),
                'max_coverage_amount': Decimal('50000000.00'),
                'base_rate_percent': Decimal('0.4800'),
            },
        ]

        prod_map = {}
        for item in products_data:
            prod, _ = InsuranceProduct.objects.update_or_create(product_code=item['product_code'], defaults=item)
            prod_map[item['product_code']] = prod

        # Seed sample policy, payment, and claim if none exist yet
        if not Policy.objects.exists():
            holder1 = PolicyHolder.objects.create(
                customer=customer,
                full_name='Priya Sharma',
                relationship='SELF',
                date_of_birth=date(1993, 5, 14),
                declared_risk_factors={'age': 33, 'smoker': False, 'pre_existing_conditions': False},
            )
            pol1 = Policy.objects.create(
                policy_number='INS-HEA-DEMO1001',
                customer=customer,
                product=prod_map['HLT-IND-01'],
                policy_holder=holder1,
                coverage_amount=Decimal('500000.00'),
                premium_amount=Decimal('10325.00'),
                duration_years=1,
                coverage_tier='STANDARD',
                start_date=date.today() - timedelta(days=45),
                end_date=date.today() + timedelta(days=320),
                status=Policy.Status.ACTIVE,
            )
            Payment.objects.create(
                transaction_reference='SIMTX-DEMO100001',
                receipt_number='RCPT-DEMO100001',
                customer=customer,
                policy=pol1,
                amount=pol1.premium_amount,
                payment_method='SIMULATED_GATEWAY',
                status=Payment.Status.SUCCESS,
                paid_at=timezone.now() - timedelta(days=45),
            )
            evaluate_and_save_risk_assessment(
                customer=customer,
                policy=pol1,
                category_code='HEALTH',
                age=33,
                coverage_amount=500000.0,
                duration_years=1,
                declared_risk_factors={'smoker': False, 'pre_existing_conditions': False},
            )

            holder2 = PolicyHolder.objects.create(
                customer=customer,
                full_name='Priya Sharma',
                relationship='SELF',
                vehicle_registration='KA01AB1234',
                vehicle_type='CAR',
                declared_risk_factors={'age': 33, 'vehicle_age_years': 3},
            )
            pol2 = Policy.objects.create(
                policy_number='INS-VEH-DEMO1002',
                customer=customer,
                product=prod_map['VEH-CAR-01'],
                policy_holder=holder2,
                coverage_amount=Decimal('600000.00'),
                premium_amount=Decimal('22549.80'),
                duration_years=1,
                coverage_tier='COMPREHENSIVE',
                start_date=date.today() - timedelta(days=10),
                end_date=date.today() + timedelta(days=355),
                status=Policy.Status.ACTIVE,
            )
            Payment.objects.create(
                transaction_reference='SIMTX-DEMO100002',
                receipt_number='RCPT-DEMO100002',
                customer=customer,
                policy=pol2,
                amount=pol2.premium_amount,
                payment_method='SIMULATED_UPI',
                status=Payment.Status.SUCCESS,
                paid_at=timezone.now() - timedelta(days=10),
            )

            claim = Claim.objects.create(
                claim_reference='CLM-DEMO1001',
                customer=customer,
                policy=pol1,
                claim_amount=Decimal('45000.00'),
                incident_date=date.today() - timedelta(days=5),
                title='In-patient fever hospitalization',
                description='3-day hospital admission for viral infection with diagnostic lab tests.',
                status=Claim.Status.UNDER_REVIEW,
            )
            evaluate_claim_fraud_and_alert(claim=claim)

            create_notification(
                user=customer_user,
                notification_type='POLICY',
                title='Welcome to InsureTech Demo',
                message='Two sample active policies and one sample claim have been seeded for exploration.',
                link_url='/dashboard',
            )

        self.stdout.write(self.style.SUCCESS('InsureTech seed_data completed successfully.'))
        self.stdout.write('Demo accounts (local dev): admin_demo | customer_demo')
