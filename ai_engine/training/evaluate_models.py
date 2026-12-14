"""Local holdout evaluation metrics for InsureTech Risk & Fraud models."""
from __future__ import annotations

import json
import numpy as np

from ai_engine.datasets.synthetic_generator import generate_fraud_dataset, generate_underwriting_dataset
from ai_engine.training.train_models import (
    MODELS_DIR,
    _encode_fraud_features,
    _encode_risk_features,
    train_all_local_models,
)


def evaluate_local_models() -> dict:
    """Evaluate local underwriting risk & fraud models on deterministic 20% holdout splits."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    weights_path = MODELS_DIR / 'local_model_weights.json'
    if not weights_path.exists():
        train_all_local_models()

    with open(weights_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    # Risk holdout evaluation (last 20% of deterministic dataset)
    risk_rows = generate_underwriting_dataset(n_samples=800, seed=42)
    risk_test = risk_rows[640:]
    X_r = np.array([_encode_risk_features(r) for r in risk_test], dtype=np.float64)
    y_r = np.array([r['risk_score'] for r in risk_test], dtype=np.float64)

    sk_risk_path = MODELS_DIR / 'sklearn_risk_model.pkl'
    if sk_risk_path.exists():
        import pickle

        with open(sk_risk_path, 'rb') as f:
            sk_risk = pickle.load(f)
        y_r_pred = sk_risk.predict(X_r)
    else:
        w_r = np.array(meta['risk_weights'], dtype=np.float64)
        y_r_pred = np.hstack([np.ones((X_r.shape[0], 1)), X_r]) @ w_r

    y_r_pred = np.clip(y_r_pred, 5.0, 98.0)
    mae = float(np.mean(np.abs(y_r - y_r_pred)))
    rmse = float(np.sqrt(np.mean((y_r - y_r_pred) ** 2)))
    ss_res = float(np.sum((y_r - y_r_pred) ** 2))
    ss_tot = float(np.sum((y_r - np.mean(y_r)) ** 2)) or 1.0
    r2 = float(1.0 - ss_res / ss_tot)

    # Fraud holdout evaluation (last 20% of deterministic dataset)
    fraud_rows = generate_fraud_dataset(n_samples=800, seed=108)
    fraud_test = fraud_rows[640:]
    X_f = np.array([_encode_fraud_features(r) for r in fraud_test], dtype=np.float64)
    y_f = np.array([r['is_fraud'] for r in fraud_test], dtype=int)

    sk_fraud_path = MODELS_DIR / 'sklearn_fraud_models.pkl'
    if sk_fraud_path.exists():
        import pickle

        with open(sk_fraud_path, 'rb') as f:
            bundle = pickle.load(f)
        y_f_pred = bundle['classifier'].predict(X_f).astype(int)
    else:
        w_f = np.array(meta['fraud_weights'], dtype=np.float64)
        logits = np.clip(np.hstack([np.ones((X_f.shape[0], 1)), X_f]) @ w_f, -30, 30)
        probs = 1.0 / (1.0 + np.exp(-logits))
        y_f_pred = (probs >= 0.5).astype(int)

    tp = int(np.sum((y_f == 1) & (y_f_pred == 1)))
    fp = int(np.sum((y_f == 0) & (y_f_pred == 1)))
    tn = int(np.sum((y_f == 0) & (y_f_pred == 0)))
    fn = int(np.sum((y_f == 1) & (y_f_pred == 0)))

    accuracy = float((tp + tn) / max(len(y_f), 1))
    precision = float(tp / max(tp + fp, 1))
    recall = float(tp / max(tp + fn, 1))
    f1 = float(2 * precision * recall / max(precision + recall, 1e-9))

    metrics = {
        'backend': meta.get('backend', 'numpy-baseline'),
        'risk_assessment_metrics': {
            'holdout_samples': len(risk_test),
            'mae': round(mae, 3),
            'rmse': round(rmse, 3),
            'r2_score': round(r2, 4),
        },
        'fraud_detection_metrics': {
            'holdout_samples': len(fraud_test),
            'accuracy': round(accuracy, 4),
            'precision': round(precision, 4),
            'recall': round(recall, 4),
            'f1_score': round(f1, 4),
            'confusion_matrix': {'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn},
        },
    }

    with open(MODELS_DIR / 'model_metrics.json', 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    return metrics
