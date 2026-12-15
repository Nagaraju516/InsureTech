from datetime import date, timedelta
import pytest

from apps.policies.models import Policy


@pytest.mark.unit
@pytest.mark.django_db
def test_policy_is_expiring_soon_flag_only_true_within_30_days_for_active(api_client, customer_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['LIFE'].id

    created = api_client.post(
        '/api/policies/purchase/',
        {
            'product_id': prod_id,
            'coverage_amount': '600000.00',
            'duration_years': 5,
            'nominee_name': 'Asha Rao',
            'nominee_relationship': 'Spouse',
        },
        format='json',
    )
    assert created.status_code == 201
    assert created.data['is_expiring_soon'] is False  # Pending payment

    policy = Policy.objects.get(pk=created.data['id'])
    policy.status = Policy.Status.ACTIVE
    policy.end_date = date.today() + timedelta(days=15)
    policy.save(update_fields=['status', 'end_date'])

    detail = api_client.get(f'/api/policies/{policy.id}/')
    assert detail.status_code == 200
    assert detail.data['is_expiring_soon'] is True
