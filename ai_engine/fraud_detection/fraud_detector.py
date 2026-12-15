"""Local explainable Fraud Detection engine combining ML scoring + transparent rules."""
from __future__ import annotations

import json
import pickle
import numpy as np

from ai_engine.training.train_models import MODELS_DIR, _encode_fraud_features, train_all_local_models


def classify_fraud_severity(score: float) -> tuple[str, str]:
    """Map numeric fraud score to severity level and human-review recommendation."""
    if score >= 75:
        return (
            'CRITICAL',
            'Escalate for senior investigator audit and request original supporting documents before any payout.',
        )
    if score >= 50:
        return (
            'HIGH',
            'Hold for manual verification: cross-check incident timeline, policy coverage, and claimant history.',
        )
    if score >= 25:
        return ('MEDIUM', 'Perform standard secondary verification during claim review.')
    return ('LOW', 'No significant anomalies detected; proceed with standard human administrator review.')


def _load_fraud_artifacts():
    weights_path = MODELS_DIR / 'local_model_weights.json'
    if not weights_path.exists():
        train_all_local_models()
    with open(weights_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    sk_bundle = None
    sk_path = MODELS_DIR / 'sklearn_fraud_models.pkl'
    if sk_path.exists():
        try:
            with open(sk_path, 'rb') as f:
                sk_bundle = pickle.load(f)
        except Exception:
            sk_bundle = None
    return meta, sk_bundle


def evaluate_claim_fraud(
    *,
    claim_amount: float,
    policy_coverage_amount: float,
    days_since_policy_start: int,
    prior_claims_count: int,
    recent_claims_30d: int,
    duplicate_reference_or_pattern: bool,
    inconsistent_dates_or_details: bool,
    inconsistency_reasons: list[str] | None = None,
) -> dict:
    """
    Combine transparent rule-based checks with local ML anomaly/classification scoring.
    Strictly advisory: NEVER auto-approves or auto-rejects claims.
    """
    inconsistency_reasons = inconsistency_reasons or []
    ratio = float(claim_amount) / max(float(policy_coverage_amount or 1.0), 1.0)

    indicators: list[dict] = []
    rule_points = 0.0

    if ratio > 1.0:
        rule_points += 45.0
        indicators.append(
            {
                'code': 'EXCEEDS_COVERAGE',
                'severity': 'CRITICAL',
                'detail': f'Claim amount (₹{claim_amount:,.2f}) exceeds policy coverage (₹{policy_coverage_amount:,.2f}).',
            }
        )
    elif ratio >= 0.75:
        rule_points += 26.0
        indicators.append(
            {
                'code': 'UNUSUAL_HIGH_CLAIM_RATIO',
                'severity': 'HIGH',
                'detail': f'Claim requests {ratio * 100:.1f}% of total policy coverage.',
            }
        )

    if 0 <= days_since_policy_start <= 14:
        rule_points += 22.0
        indicators.append(
            {
                'code': 'EARLY_CLAIM_AFTER_INCEPTION',
                'severity': 'MEDIUM',
                'detail': f'Incident occurred only {days_since_policy_start} day(s) after policy start.',
            }
        )

    if recent_claims_30d >= 2:
        rule_points += 25.0
        indicators.append(
            {
                'code': 'HIGH_CLAIM_FREQUENCY_30D',
                'severity': 'HIGH',
                'detail': f'{recent_claims_30d} prior claim(s) submitted within the last 30 days.',
            }
        )
    elif prior_claims_count >= 3:
        rule_points += 16.0
        indicators.append(
            {
                'code': 'REPEATED_CLAIMS_HISTORY',
                'severity': 'MEDIUM',
                'detail': f'Customer has {prior_claims_count} prior claims on record.',
            }
        )

    if duplicate_reference_or_pattern:
        rule_points += 35.0
        indicators.append(
            {
                'code': 'DUPLICATE_CLAIM_PATTERN',
                'severity': 'HIGH',
                'detail': 'Matches a previous claim amount/incident date or duplicate reference pattern.',
            }
        )

    if inconsistent_dates_or_details:
        rule_points += 30.0
        detail_msg = '; '.join(inconsistency_reasons) if inconsistency_reasons else 'Incident details conflict with policy coverage window or metadata.'
        indicators.append(
            {
                'code': 'POLICY_CLAIM_INCONSISTENCY',
                'severity': 'HIGH',
                'detail': detail_msg,
            }
        )

    # Local ML scoring
    feature_row = {
        'claim_to_coverage_ratio': ratio,
        'days_since_policy_start': max(days_since_policy_start, 0),
        'prior_claims_count': prior_claims_count,
        'recent_claims_30d': recent_claims_30d,
        'duplicate_signal': 1 if duplicate_reference_or_pattern else 0,
        'inconsistent_signal': 1 if inconsistent_dates_or_details else 0,
    }
    vec = np.array(_encode_fraud_features(feature_row), dtype=np.float64)
    meta, sk_bundle = _load_fraud_artifacts()

    if sk_bundle is not None:
        clf_prob = float(sk_bundle['classifier'].predict_proba(vec.reshape(1, -1))[0][1]) * 100.0
        iso_raw = float(sk_bundle['isolation_forest'].decision_function(vec.reshape(1, -1))[0])
        anomaly_bonus = float(np.clip((0.1 - iso_raw) * 60.0, 0.0, 30.0))
        ml_score = float(np.clip(0.75 * clf_prob + 0.25 * (clf_prob + anomaly_bonus), 0.0, 100.0))
        ml_engine = 'Scikit-learn RandomForest + IsolationForest'
    else:
        w = np.array(meta['fraud_weights'], dtype=np.float64)
        mean = np.array(meta['fraud_normal_mean'], dtype=np.float64)
        std = np.array(meta['fraud_normal_std'], dtype=np.float64)
        z_dist = float(np.sqrt(np.mean(((vec - mean) / std) ** 2)))
        z_score_scaled = float(np.clip((z_dist - 0.9) * 18.0, 0.0, 100.0))
        logit = float(np.clip(np.concatenate([[1.0], vec]) @ w, -30, 30))
        prob = (1.0 / (1.0 + np.exp(-logit))) * 100.0
        ml_score = float(np.clip(0.65 * prob + 0.35 * z_score_scaled, 0.0, 100.0))
        ml_engine = 'NumPy Logistic + Z-Score Anomaly Detector'

    combined_score = round(float(np.clip(max(rule_points, 0.55 * rule_points + 0.45 * ml_score), 0.0, 99.0)), 2)
    severity, recommendation = classify_fraud_severity(combined_score)

    should_alert = combined_score >= 25.0 or len(indicators) > 0
    if not indicators and combined_score >= 25.0:
        indicators.append(
            {
                'code': 'STATISTICAL_ANOMALY',
                'severity': severity,
                'detail': f'{ml_engine} flagged elevated deviation from synthetic baseline claim patterns.',
            }
        )

    explanation = (
        f"Advisory fraud score {combined_score}/100 ({severity}) generated by {ml_engine} + rule checks. "
        f"Detected {len(indicators)} indicator(s). Human administrator decision is strictly required."
    )

    return {
        'fraud_score': combined_score,
        'ml_component_score': round(ml_score, 2),
        'rule_component_score': round(rule_points, 2),
        'severity': severity,
        'suspicious_indicators': indicators,
        'explanation': explanation,
        'review_recommendation': recommendation,
        'should_create_alert': should_alert,
        'engine': ml_engine,
        'is_advisory': True,
    }
