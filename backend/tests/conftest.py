from datetime import date, timedelta
from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.customers.models import Customer
from apps.insurance.models import InsuranceCategory, InsuranceProduct

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def seeded_catalog(db):
    health = InsuranceCategory.objects.create(
        code='HEALTH',
        name='Health Insurance',
        description='Health cover',
        eligibility_summary='18-75 yrs',
        claim_requirements_summary='Hospital bills',
    )
    life = InsuranceCategory.objects.create(
        code='LIFE',
        name='Life Insurance',
        description='Life cover',
        eligibility_summary='18-65 yrs',
        claim_requirements_summary='Nominee ID',
    )
    vehicle = InsuranceCategory.objects.create(
        code='VEHICLE',
        name='Vehicle Insurance',
        description='Vehicle cover',
        eligibility_summary='Registered vehicle',
        claim_requirements_summary='RC + repair estimate',
    )
    prop = InsuranceCategory.objects.create(
        code='PROPERTY',
        name='Property Insurance',
        description='Property cover',
        eligibility_summary='Property owner',
        claim_requirements_summary='Damage photos',
    )

    p_health = InsuranceProduct.objects.create(
        category=health,
        product_code='HLTH-T-01',
        name='Test Health Guard',
        sub_type='Individual Health',
        summary='Health plan',
        coverage_details=['Hospitalization'],
        exclusions=['Cosmetic'],
        eligibility_rules={'min_age': 18, 'max_age': 75},
        min_coverage_amount=Decimal('100000.00'),
        max_coverage_amount=Decimal('2500000.00'),
        base_rate_percent=Decimal('1.8000'),
        min_duration_years=1,
        max_duration_years=5,
    )
    p_life = InsuranceProduct.objects.create(
        category=life,
        product_code='LIFE-T-01',
        name='Test Term Life',
        sub_type='Term Life',
        summary='Life plan',
        coverage_details=['Death benefit'],
        exclusions=['Fraud'],
        eligibility_rules={'min_age': 18, 'max_age': 65},
        min_coverage_amount=Decimal('500000.00'),
        max_coverage_amount=Decimal('10000000.00'),
        base_rate_percent=Decimal('0.6000'),
        min_duration_years=5,
        max_duration_years=30,
    )
    p_vehicle = InsuranceProduct.objects.create(
        category=vehicle,
        product_code='VEH-T-01',
        name='Test Car Cover',
        sub_type='Car Insurance',
        summary='Car plan',
        coverage_details=['Collision'],
        exclusions=['Unlicensed driving'],
        eligibility_rules={'min_age': 18, 'max_age': 80},
        min_coverage_amount=Decimal('100000.00'),
        max_coverage_amount=Decimal('3000000.00'),
        base_rate_percent=Decimal('2.4000'),
        min_duration_years=1,
        max_duration_years=3,
    )
    p_prop = InsuranceProduct.objects.create(
        category=prop,
        product_code='PROP-T-01',
        name='Test Home Shield',
        sub_type='Home Insurance',
        summary='Property plan',
        coverage_details=['Fire & structure'],
        exclusions=['War'],
        eligibility_rules={'min_age': 18, 'max_age': 85},
        min_coverage_amount=Decimal('250000.00'),
        max_coverage_amount=Decimal('20000000.00'),
        base_rate_percent=Decimal('0.4500'),
        min_duration_years=1,
        max_duration_years=10,
    )
    return {
        'categories': {'HEALTH': health, 'LIFE': life, 'VEHICLE': vehicle, 'PROPERTY': prop},
        'products': {'HEALTH': p_health, 'LIFE': p_life, 'VEHICLE': p_vehicle, 'PROPERTY': p_prop},
    }


@pytest.fixture
def customer_user(db):
    user = User.objects.create_user(
        username='cust1',
        email='cust1@example.local',
        password='StrongPassword!123',
        first_name='Maya',
        last_name='Rao',
        role=User.Role.CUSTOMER,
    )
    Customer.objects.create(
        user=user,
        phone='+91-9800000010',
        date_of_birth=date(1994, 4, 10),
        city='Pune',
        state='Maharashtra',
    )
    return user


@pytest.fixture
def second_customer_user(db):
    user = User.objects.create_user(
        username='cust2',
        email='cust2@example.local',
        password='StrongPassword!123',
        first_name='Vikram',
        last_name='Nair',
        role=User.Role.CUSTOMER,
    )
    Customer.objects.create(user=user, date_of_birth=date(1990, 2, 1))
    return user


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username='admin1',
        email='admin1@example.local',
        password='AdminStrong!123',
        first_name='Admin',
        last_name='User',
        role=User.Role.ADMIN,
        is_staff=True,
    )
