import pytest

from ai_engine.prediction.risk_assessor import classify_risk_band


@pytest.mark.ai
@pytest.mark.parametrize(
    'score,expected',
    [
        (10.0, 'Low'),
        (29.99, 'Low'),
        (30.0, 'Moderate'),
        (54.99, 'Moderate'),
        (55.0, 'High'),
        (74.99, 'High'),
        (75.0, 'Very High'),
        (98.0, 'Very High'),
    ],
)
def test_classify_risk_band_boundaries(score, expected):
    assert classify_risk_band(score) == expected
