import pytest


@pytest.mark.integration
@pytest.mark.django_db
def test_ratings_aggregation_duplicate_prevention_and_admin_moderation(
    api_client, customer_user, second_customer_user, admin_user
):
    # Initial empty state (zero fabricated reviews)
    init = api_client.get('/api/analytics/ratings/')
    assert init.status_code == 200
    assert init.data['total_reviews'] == 0
    assert init.data['average_rating'] is None

    # Customer 1 submits 9/10
    api_client.force_authenticate(user=customer_user)
    r1 = api_client.post(
        '/api/analytics/ratings/submit/',
        {'reviewable_type': 'PLATFORM', 'reviewable_id': 0, 'rating': 9, 'feedback': 'Very smooth premium calculator flow.'},
        format='json',
    )
    assert r1.status_code == 201
    rating1_id = r1.data['id']

    # Duplicate from Customer 1 blocked
    dup = api_client.post(
        '/api/analytics/ratings/submit/',
        {'reviewable_type': 'PLATFORM', 'reviewable_id': 0, 'rating': 10, 'feedback': 'Second rating attempt rejected.'},
        format='json',
    )
    assert dup.status_code == 400

    # Customer 2 submits 7/10
    api_client.force_authenticate(user=second_customer_user)
    r2 = api_client.post(
        '/api/analytics/ratings/submit/',
        {'reviewable_type': 'PLATFORM', 'reviewable_id': 0, 'rating': 7, 'feedback': 'Claim tracking timeline is informative.'},
        format='json',
    )
    assert r2.status_code == 201

    summary = api_client.get('/api/analytics/ratings/')
    assert summary.data['total_reviews'] == 2
    assert summary.data['average_rating'] == 8.0
    dist_map = {item['score']: item['count'] for item in summary.data['distribution']}
    assert dist_map[9] == 1 and dist_map[7] == 1

    # Customer blocked from moderating
    assert (
        api_client.patch(
            f'/api/analytics/ratings/{rating1_id}/moderate/',
            {'is_moderated_hidden': True, 'moderation_reason': 'Unauthorized attempt'},
            format='json',
        ).status_code
        == 403
    )

    # Admin hides Customer 1 review -> public summary reflects only Customer 2 (7.0)
    api_client.force_authenticate(user=admin_user)
    mod = api_client.patch(
        f'/api/analytics/ratings/{rating1_id}/moderate/',
        {'is_moderated_hidden': True, 'moderation_reason': 'Moderated during QA'},
        format='json',
    )
    assert mod.status_code == 200
    after_mod = api_client.get('/api/analytics/ratings/')
    assert after_mod.data['total_reviews'] == 1
    assert after_mod.data['average_rating'] == 7.0
