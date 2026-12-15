import pytest

from ai_engine.datasets.synthetic_generator import generate_fraud_dataset, generate_underwriting_dataset


@pytest.mark.ai
def test_synthetic_generators_are_deterministic_and_null_free():
    u1 = generate_underwriting_dataset(n_samples=100, seed=42)
    u2 = generate_underwriting_dataset(n_samples=100, seed=42)
    assert u1 == u2
    assert all(None not in row.values() for row in u1)

    f1 = generate_fraud_dataset(n_samples=100, seed=108)
    f2 = generate_fraud_dataset(n_samples=100, seed=108)
    assert f1 == f2
    assert all(row['is_fraud'] in (0, 1) for row in f1)
