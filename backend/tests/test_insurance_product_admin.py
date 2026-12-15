import pytest

from apps.analytics.models import AuditLog


@pytest.mark.security
@pytest.mark.django_db
def test_admin_can_create_and_toggle_product_while_customer_blocked(api_client, seeded_catalog, customer_user, admin_user):
    health_cat = seeded_catalog['categories']['HEALTH'].id
    payload = {
        'category': health_cat,
        'product_code': 'HLTH-NEW-99',
        'name': 'Senior Care Guard',
        'sub_type': 'Senior Health',
        'summary': 'Targeted plan for senior hospitalization expenses.',
        'coverage_details': ['ICU cover'],
        'exclusions': ['Cosmetic surgery'],
        'eligibility_rules': {'min_age': 50, 'max_age': 80},
        'min_coverage_amount': '200000.00',
        'max_coverage_amount': '1500000.00',
        'base_rate_percent': '2.5000',
        'min_duration_years': 1,
        'max_duration_years': 5,
    }

    api_client.force_authenticate(user=customer_user)
    blocked = api_client.post('/api/insurance/products/', payload, format='json')
    assert blocked.status_code == 403

    api_client.force_authenticate(user=admin_user)
    created = api_client.post('/api/insurance/products/', payload, format='json')
    assert created.status_code == 201
    prod_id = created.data['id']
    assert AuditLog.objects.filter(actor=admin_user, action='PRODUCT_CREATED', entity_id=prod_id).exists()

    toggled = api_client.post(f'/api/insurance/products/{prod_id}/toggle-active/', {}, format='json')
    assert toggled.status_code == 200
    assert toggled.data['is_active'] is False

    # Public catalog must exclude deactivated products
    api_client.force_authenticate(user=None)
    pub = api_client.get('/api/insurance/products/?search=HLTH-NEW-99')
    assert pub.status_code == 200
    items = pub.data['results'] if isinstance(pub.data, dict) and 'results' in pub.data else pub.data
    assert len(items) == 0
