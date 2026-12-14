"""Local training pipeline supporting Scikit-learn (when available) + NumPy fallback."""
from __future__ import annotations

import json
import pickle
from pathlib import Path
import numpy as np

from ai_engine.datasets.synthetic_generator import (
    CATEGORY_CODES,
    generate_fraud_dataset,
    generate_underwriting_dataset,
)

MODELS_DIR = Path(__file__).resolve().parent.parent / 'models'


def _encode_risk_features(row: dict) -> list[float]:
    cat = row['category_code']
    cat_one_hot = [1.0 if cat == c else 0.0 for c in CATEGORY_CODES]
    return [
        float(row['age']) / 100.0,
        float(np.log1p(row['coverage_amount'])) / 20.0,
        float(row['duration_years']) / 40.0,
        float(row['smoker']),
        float(row['pre_existing']),
        float(row['vehicle_age']) / 20.0,
        float(row['commercial_use']),
        float(row['disaster_zone']),
        float(row['high_occ_risk']),
        *cat_one_hot,
    ]


def _encode_fraud_features(row: dict) -> list[float]:
    return [
        float(row['claim_to_coverage_ratio']),
        float(max(0, 30 - row['days_since_policy_start'])) / 30.0,
        float(row['prior_claims_count']) / 5.0,
        float(row['recent_claims_30d']) / 3.0,
        float(row['duplicate_signal']),
        float(row['inconsistent_signal']),
    ]


def train_all_local_models() -> dict:
    """Train both underwriting risk & fraud models locally without external APIs (80% train split)."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    risk_rows = generate_underwriting_dataset(n_samples=800, seed=42)[:640]
    fraud_rows = generate_fraud_dataset(n_samples=800, seed=108)[:640]

    X_risk = np.array([_encode_risk_features(r) for r in risk_rows], dtype=np.float64)
    y_risk = np.array([r['risk_score'] for r in risk_rows], dtype=np.float64)

    # Pure NumPy Ridge Regression baseline (always trained & saved)
    X_r_bias = np.hstack([np.ones((X_risk.shape[0], 1)), X_risk])
    reg_eye = np.eye(X_r_bias.shape[1]) * 0.5
    reg_eye[0, 0] = 0.0
    risk_weights = np.linalg.solve(X_r_bias.T @ X_r_bias + reg_eye, X_r_bias.T @ y_risk)

    X_fraud = np.array([_encode_fraud_features(r) for r in fraud_rows], dtype=np.float64)
    y_fraud = np.array([r['is_fraud'] for r in fraud_rows], dtype=np.float64)

    # Pure NumPy Logistic Regression via gradient descent (always trained & saved)
    X_f_bias = np.hstack([np.ones((X_fraud.shape[0], 1)), X_fraud])
    w_fraud = np.zeros(X_f_bias.shape[1], dtype=np.float64)
    lr = 0.35
    for _ in range(450):
        z = np.clip(X_f_bias @ w_fraud, -30, 30)
        preds = 1.0 / (1.0 + np.exp(-z))
        grad = (X_f_bias.T @ (preds - y_fraud)) / len(y_fraud) + 0.01 * w_fraud
        grad[0] -= 0.01 * w_fraud[0]
        w_fraud -= lr * grad

    normal_mask = y_fraud == 0
    normal_mean = X_fraud[normal_mask].mean(axis=0)
    normal_std = np.maximum(X_fraud[normal_mask].std(axis=0), 0.08)

    artifacts_meta = {
        'backend': 'numpy-baseline',
        'risk_weights': risk_weights.tolist(),
        'fraud_weights': w_fraud.tolist(),
        'fraud_normal_mean': normal_mean.tolist(),
        'fraud_normal_std': normal_std.tolist(),
    }

    # Optional Scikit-learn enhancement when scikit-learn is installed
    try:
        from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor

        rf_risk = RandomForestRegressor(n_estimators=80, max_depth=8, random_state=42)
        rf_risk.fit(X_risk, y_risk)

        rf_fraud = RandomForestClassifier(n_estimators=80, max_depth=6, random_state=108)
        rf_fraud.fit(X_fraud, y_fraud)

        iso_fraud = IsolationForest(contamination=0.20, random_state=108)
        iso_fraud.fit(X_fraud[normal_mask])

        with open(MODELS_DIR / 'sklearn_risk_model.pkl', 'wb') as f:
            pickle.dump(rf_risk, f)
        with open(MODELS_DIR / 'sklearn_fraud_models.pkl', 'wb') as f:
            pickle.dump({'classifier': rf_fraud, 'isolation_forest': iso_fraud}, f)

        artifacts_meta['backend'] = 'scikit-learn+numpy'
    except ImportError:
        pass

    with open(MODELS_DIR / 'local_model_weights.json', 'w', encoding='utf-8') as f:
        json.dump(artifacts_meta, f, indent=2)

    return {
        'backend': artifacts_meta['backend'],
        'risk_samples': len(risk_rows),
        'fraud_samples': len(fraud_rows),
        'models_dir': str(MODELS_DIR),
    }


if __name__ == '__main__':
    print(json.dumps(train_all_local_models(), indent=2))
