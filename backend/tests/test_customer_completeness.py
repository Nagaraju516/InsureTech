from datetime import date, timedelta
import pytest


@pytest.mark.unit
@pytest.mark.django_db
def test_customer_profile_completeness_and_dob_validation(api_client, customer_user):
    api_client.force_authenticate(user=customer_user)

    res = api_client.get('/api/customers/me/')
    assert res.status_code == 200
    assert 0 <= res.data['profile_completeness'] <= 100
    assert 'emergency_contact' in res.data['missing_fields']

    # Future DOB rejected
    future_dob = (date.today() + timedelta(days=5)).isoformat()
    bad = api_client.patch('/api/customers/me/', {'date_of_birth': future_dob}, format='json')
    assert bad.status_code == 400

    # Complete all remaining fields
    patch_res = api_client.patch(
        '/api/customers/me/',
        {
            'address_line1': '12 MG Road',
            'postal_code': '411001',
            'occupation': 'Engineer',
            'emergency_contact': '+91-9800009999',
        },
        format='json',
    )
    assert patch_res.status_code == 200
    assert patch_res.data['profile_completeness'] == 100
    assert patch_res.data['missing_fields'] == []
