from datetime import date
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.security
@pytest.mark.django_db
def test_claim_document_upload_rejects_exe_and_oversized_and_enforces_download_acl(
    api_client, customer_user, second_customer_user, seeded_catalog
):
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

    claim = api_client.post(
        '/api/claims/submit/',
        {
            'policy_id': policy_id,
            'claim_amount': '25000.00',
            'incident_date': date.today().isoformat(),
            'title': 'Hospital Bill Claim',
            'description': 'Hospital invoice evidence verification test.',
        },
        format='json',
    )
    assert claim.status_code == 201
    claim_id = claim.data['id']

    # Reject disallowed executable extension
    exe = SimpleUploadedFile('malware.exe', b'MZ\x90\x00', content_type='application/x-msdownload')
    bad_ext = api_client.post(f'/api/claims/{claim_id}/documents/', {'file': exe}, format='multipart')
    assert bad_ext.status_code == 400

    # Reject > 5 MB file
    oversized = SimpleUploadedFile('huge.pdf', b'%PDF-1.4\n' + b'0' * (5 * 1024 * 1024 + 32), content_type='application/pdf')
    bad_size = api_client.post(f'/api/claims/{claim_id}/documents/', {'file': oversized}, format='multipart')
    assert bad_size.status_code == 400

    # Accept valid PDF
    valid_pdf = SimpleUploadedFile('hospital_bill.pdf', b'%PDF-1.4\nValid receipt', content_type='application/pdf')
    ok = api_client.post(f'/api/claims/{claim_id}/documents/', {'file': valid_pdf}, format='multipart')
    assert ok.status_code == 201
    doc_id = ok.data['id']

    # Other customer blocked from download
    api_client.force_authenticate(user=second_customer_user)
    assert api_client.get(f'/api/claims/documents/{doc_id}/download/').status_code == 403

    # Owner succeeds
    api_client.force_authenticate(user=customer_user)
    dl = api_client.get(f'/api/claims/documents/{doc_id}/download/')
    assert dl.status_code == 200
