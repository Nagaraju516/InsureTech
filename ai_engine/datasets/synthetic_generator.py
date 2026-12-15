"""Synthetic dataset generators for local underwriting risk and claims fraud training."""
from __future__ import annotations

import numpy as np

CATEGORY_CODES = ['HEALTH', 'LIFE', 'VEHICLE', 'PROPERTY']


def generate_underwriting_dataset(n_samples: int = 800, seed: int = 42) -> list[dict]:
    """Generate deterministic synthetic insurance application records for risk modeling."""
    rng = np.random.default_rng(seed)
    rows: list[dict] = []

    for _ in range(n_samples):
        cat = str(rng.choice(CATEGORY_CODES))
        age = int(rng.integers(18, 78))
        coverage = float(rng.choice([100000, 250000, 500000, 1000000, 2500000, 5000000]))
        duration = int(rng.integers(1, 31))
        smoker = int(rng.random() < 0.22)
        pre_existing = int(rng.random() < (0.12 if age < 45 else 0.35))
        vehicle_age = int(rng.integers(0, 16)) if cat == 'VEHICLE' else 0
        commercial_use = int(rng.random() < 0.18) if cat in ('VEHICLE', 'PROPERTY') else 0
        disaster_zone = int(rng.random() < 0.20) if cat == 'PROPERTY' else 0
        high_occ_risk = int(rng.random() < 0.15) if cat == 'LIFE' else 0

        # Ground-truth synthetic risk signal (0-100)
        score = 16.0
        if age > 55:
            score += (age - 55) * 0.9
        elif age < 25 and cat == 'VEHICLE':
            score += 12.0
        score += min(coverage / 500000.0, 10.0) * 1.4
        score += min(duration, 25) * 0.35
        score += smoker * (16.0 if cat in ('HEALTH', 'LIFE') else 4.0)
        score += pre_existing * (18.0 if cat == 'HEALTH' else 8.0)
        score += vehicle_age * 1.1
        score += commercial_use * 11.0
        score += disaster_zone * 15.0
        score += high_occ_risk * 14.0
        noise = float(rng.normal(0, 3.0))
        risk_score = float(np.clip(score + noise, 5.0, 98.0))

        rows.append(
            {
                'age': age,
                'category_code': cat,
                'coverage_amount': coverage,
                'duration_years': duration,
                'smoker': smoker,
                'pre_existing': pre_existing,
                'vehicle_age': vehicle_age,
                'commercial_use': commercial_use,
                'disaster_zone': disaster_zone,
                'high_occ_risk': high_occ_risk,
                'risk_score': round(risk_score, 2),
            }
        )
    return rows


def generate_fraud_dataset(n_samples: int = 800, seed: int = 108) -> list[dict]:
    """Generate deterministic synthetic claim feature vectors with normal and anomalous patterns."""
    rng = np.random.default_rng(seed)
    rows: list[dict] = []

    for i in range(n_samples):
        is_fraud = 1 if (i % 5 == 0) else 0
        if is_fraud:
            ratio = float(rng.uniform(0.68, 1.15))
            days_since_start = int(rng.integers(0, 22))
            prior_claims = int(rng.integers(2, 7))
            recent_30d = int(rng.integers(1, 4))
            dup_flag = int(rng.random() < 0.45)
            inconsistent_flag = int(rng.random() < 0.55)
        else:
            ratio = float(rng.uniform(0.03, 0.42))
            days_since_start = int(rng.integers(30, 900))
            prior_claims = int(rng.integers(0, 2))
            recent_30d = int(rng.random() < 0.08)
            dup_flag = 0
            inconsistent_flag = 0

        rows.append(
            {
                'claim_to_coverage_ratio': round(ratio, 4),
                'days_since_policy_start': days_since_start,
                'prior_claims_count': prior_claims,
                'recent_claims_30d': recent_30d,
                'duplicate_signal': dup_flag,
                'inconsistent_signal': inconsistent_flag,
                'is_fraud': is_fraud,
            }
        )
    return rows


def summarize_synthetic_datasets(n_samples: int = 800) -> dict:
    """Compute category distribution, mean risk score, and fraud prevalence for diagnostics."""
    underwriting = generate_underwriting_dataset(n_samples=n_samples)
    fraud = generate_fraud_dataset(n_samples=n_samples)
    category_counts = {cat: sum(1 for row in underwriting if row['category_code'] == cat) for cat in CATEGORY_CODES}
    mean_risk = round(sum(row['risk_score'] for row in underwriting) / max(len(underwriting), 1), 2)
    fraud_positives = sum(1 for row in fraud if row['is_fraud'] == 1)
    return {
        'underwriting_samples': len(underwriting),
        'fraud_samples': len(fraud),
        'category_counts': category_counts,
        'mean_risk_score': mean_risk,
        'fraud_rate_percent': round((fraud_positives / max(len(fraud), 1)) * 100.0, 2),
    }
