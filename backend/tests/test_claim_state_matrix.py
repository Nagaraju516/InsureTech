from datetime import date
import pytest


@pytest.mark.integration
@pytest.mark.django_db
def test_claim_admin_workflow_overlimit_guard_and_timeline_history(
    api_client, customer_user, admin_user, seeded_catalog
):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['VEHICLE'].id
    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '500000.00', 'duration_years': 1, 'vehicle_registration': 'KA01AB9999'},
        format='json',
    )
    policy_id = purchase.data['id']
    api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )

    claim = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': policy_id,
            'claim_amount': '40000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Bumper Repair Claim',
            'description': 'Authorized workshop bumper repair estimate attached.',
        },
        format='json',
    )
    assert claim.status_code == 201
    claim_id = claim.data['id']

    # Customer cannot self-approve claim
    forbidden = api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Approved', 'approved_amount': '40000.00'},
        format='json',
    )
    assert forbidden.status_code == 403

    # Admin blocked from approving > coverage amount
    api_client.force_authenticate(user=admin_user)
    over = api_client.post(
        f'/api/claims/admin/{claim_id}/review/',
        {'status': 'Approved', 'approved_amount': '900000.00'},
        format='json',
    )
    assert over.status_code == 400

    # Valid workflow transitions
    for next_status, amt in [('Under Review', None), ('Approved', '38000.00'), ('Settled', '38000.00')]:
        payload = {'status': next_status, 'admin_remarks': f'Moved to {next_status}'}
        if amt is not None:
            payload['approved_amount'] = amt
        step = api_client.post(f'/api/claims/admin/{claim_id}/review/', payload, format='json')
        assert step.status_code == 200
        assert step.data['status'] == next_status

    timeline = api_client.get(f'/api/claims/{claim_id}/timeline/')
    assert timeline.status_code == 200
    assert timeline.data['current_status'] == 'Settled'
    statuses = [row['status'] for row in timeline.data['timeline']]
    assert statuses == ['Submitted', 'Under Review', 'Approved', 'Settled']
