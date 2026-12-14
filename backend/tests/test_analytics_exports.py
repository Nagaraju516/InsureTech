import pytest
from apps.analytics.models import PlatformRating


@pytest.mark.django_db
def test_admin_csv_reports_audit_filters_and_rating_restore(api_client, customer_user, admin_user):
    rating = PlatformRating.objects.create(
        user=customer_user,
        reviewable_type=PlatformRating.ReviewableType.PLATFORM,
        reviewable_id=0,
        rating=8,
        feedback='Helpful policy comparison and receipt PDF.',
        is_moderated_hidden=True,
        moderation_reason='Initial check',
    )

    api_client.force_authenticate(user=admin_user)
    for rtype in ('policies', 'claims', 'payments', 'fraud'):
        csv_res = api_client.get(f'/api/analytics/reports/?report_type={rtype}&export=csv')
        assert csv_res.status_code == 200
        assert 'text/csv' in csv_res['Content-Type']

    # Invalid report type returns 400
    assert api_client.get('/api/analytics/reports/?report_type=invalid').status_code == 400

    # Restore hidden rating
    restore = api_client.patch(
        f'/api/analytics/ratings/{rating.id}/moderate/',
        {'is_moderated_hidden': False, 'moderation_reason': ''},
        format='json',
    )
    assert restore.status_code == 200
    assert restore.data['is_moderated_hidden'] is False

    # Audit log action filter
    audit_res = api_client.get('/api/analytics/audit-logs/?action=RATING_MODERATED')
    assert audit_res.status_code == 200
    assert audit_res.data['count'] >= 1
