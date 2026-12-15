from datetime import date
import pytest

from apps.analytics.views import _csv_safe_cell


@pytest.mark.security
def test_csv_safe_cell_neutralizes_formula_prefixes():
    assert _csv_safe_cell('=CMD|"/C calc"!A0').startswith("'=CMD")
    assert _csv_safe_cell('+SUM(A1:A2)').startswith("'+SUM")
    assert _csv_safe_cell('@IMPORTXML()').startswith("'@IMPORTXML")
    assert _csv_safe_cell('Normal Claim Title') == 'Normal Claim Title'


@pytest.mark.security
@pytest.mark.django_db
def test_admin_claims_csv_export_neutralizes_formula_title(api_client, customer_user, admin_user, seeded_catalog):
    api_client.force_authenticate(user=customer_user)
    prod_id = seeded_catalog['products']['HEALTH'].id
    purchase = api_client.post(
        '/api/policies/purchase/',
        {'product_id': prod_id, 'coverage_amount': '500000.00', 'duration_years': 1},
        format='json',
    )
    policy_id = purchase.data['id']
    api_client.post(
        '/api/payments/simulate/',
        {'policy_id': policy_id, 'payment_method': 'SIMULATED_UPI', 'simulate_outcome': 'SUCCESS'},
        format='json',
    )
    api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': policy_id,
            'claim_amount': '12000.00',
            'incident_date': date.today().isoformat(),
            'title': '=HYPERLINK("http://bad.local")',
            'description': 'CSV formula injection security test claim.',
        },
        format='json',
    )

    api_client.force_authenticate(user=admin_user)
    csv_res = api_client.get('/api/analytics/reports/?report_type=claims&export=csv')
    assert csv_res.status_code == 200
    body = csv_res.content.decode('utf-8')
    assert "'=HYPERLINK" in body
