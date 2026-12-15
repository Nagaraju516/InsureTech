import pytest

from ai_engine.datasets.synthetic_generator import CATEGORY_CODES, summarize_synthetic_datasets


@pytest.mark.ai
def test_summarize_synthetic_datasets_reports_balanced_categories_and_fraud_rate():
    summary = summarize_synthetic_datasets(n_samples=200)
    assert summary['underwriting_samples'] == 200
    assert summary['fraud_samples'] == 200
    assert set(summary['category_counts'].keys()) == set(CATEGORY_CODES)
    assert sum(summary['category_counts'].values()) == 200
    assert 5.0 <= summary['mean_risk_score'] <= 98.0
    assert summary['fraud_rate_percent'] == 20.0
