"""Local explainable Risk Assessment inference engine (0-100 illustrative score)."""
from __future__ import annotations

import json
import pickle
from pathlib import Path
import numpy as np

from ai_engine.datasets.synthetic_generator import CATEGORY_CODES
from ai_engine.training.train_models import MODELS_DIR, _encode_risk_features, train_all_local_models

MODEL_VERSION = 'insuretech-risk-v1.0-local'


def classify_risk_band(score: float) -> str:
    """Map continuous 0-100 risk score into qualitative underwriting risk tiers."""
    if score < 30:
        return 'Low'
    if score < 55:
        return 'Moderate'
    if score < 75:
        return 'High'
    return 'Very High'


def _load_risk_artifacts():
    weights_path = MODELS_DIR / 'local_model_weights.json'
    if not weights_path.exists():
        train_all_local_models()
    with open(weights_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    sk_model = None
    sk_path = MODELS_DIR / 'sklearn_risk_model.pkl'
    if sk_path.exists():
        try:
            with open(sk_path, 'rb') as f:
                sk_model = pickle.load(f)
        except Exception:
            sk_model = None
    return meta, sk_model


def assess_underwriting_risk(
    *,
    age: int,
    category_code: str,
    coverage_amount: float,
    duration_years: int,
    declared_risk_factors: dict | None = None,
) -> dict:
    """
    Compute an illustrative 0-100 risk score with contributing factors and explanation.
    Strictly advisory for decision support.
    """
    factors = declared_risk_factors or {}
    cat = (category_code or 'HEALTH').upper()
    if cat not in CATEGORY_CODES:
        cat = 'HEALTH'

    smoker = 1 if factors.get('smoker') else 0
    pre_existing = 1 if factors.get('pre_existing_conditions') or factors.get('pre_existing') else 0
    vehicle_age = int(factors.get('vehicle_age_years') or factors.get('vehicle_age') or 0)
    commercial_use = 1 if str(factors.get('vehicle_type', '')).upper() == 'COMMERCIAL' or str(factors.get('property_type', '')).upper() == 'COMMERCIAL' else 0
    disaster_zone = 1 if factors.get('natural_disaster_zone') else 0
    high_occ_risk = 1 if str(factors.get('occupation_risk', 'LOW')).upper() == 'HIGH' else 0

    row = {
        'age': max(18, min(int(age or 30), 95)),
        'category_code': cat,
        'coverage_amount': max(1000.0, float(coverage_amount or 100000.0)),
        'duration_years': max(1, min(int(duration_years or 1), 40)),
        'smoker': smoker,
        'pre_existing': pre_existing,
        'vehicle_age': vehicle_age,
        'commercial_use': commercial_use,
        'disaster_zone': disaster_zone,
        'high_occ_risk': high_occ_risk,
    }

    meta, sk_model = _load_risk_artifacts()
    vec = np.array(_encode_risk_features(row), dtype=np.float64)

    if sk_model is not None:
        raw_score = float(sk_model.predict(vec.reshape(1, -1))[0])
        engine_label = 'Scikit-learn RandomForestRegressor'
    else:
        weights = np.array(meta['risk_weights'], dtype=np.float64)
        vec_bias = np.concatenate([[1.0], vec])
        raw_score = float(vec_bias @ weights)
        engine_label = 'NumPy Ridge Regression (Local Synthetic Model)'

    score = round(float(np.clip(raw_score, 5.0, 98.0)), 2)
    band = classify_risk_band(score)

    contributing: list[dict] = []
    if row['age'] > 55:
        contributing.append({'factor': 'Applicant Age', 'impact': 'Elevated', 'detail': f"Age {row['age']} increases mortality/morbidity exposure."})
    elif row['age'] < 25 and cat == 'VEHICLE':
        contributing.append({'factor': 'Young Driver Profile', 'impact': 'Elevated', 'detail': f"Driver age {row['age']} carries higher vehicle claim variance."})
    else:
        contributing.append({'factor': 'Applicant Age', 'impact': 'Balanced', 'detail': f"Age {row['age']} falls within standard risk band."})

    if row['coverage_amount'] >= 2000000:
        contributing.append({'factor': 'High Sum Insured', 'impact': 'Elevated', 'detail': f"Coverage amount ₹{row['coverage_amount']:,.0f} increases exposure severity."})
    if row['duration_years'] >= 15:
        contributing.append({'factor': 'Long Policy Horizon', 'impact': 'Moderate', 'detail': f"{row['duration_years']}-year tenure extends risk horizon."})
    if smoker:
        contributing.append({'factor': 'Tobacco / Smoker Status', 'impact': 'High', 'detail': 'Declared smoker profile adds medical/mortality loading.'})
    if pre_existing:
        contributing.append({'factor': 'Pre-Existing Conditions', 'impact': 'High', 'detail': 'Declared pre-existing medical history elevates claim likelihood.'})
    if vehicle_age > 5:
        contributing.append({'factor': 'Vehicle Age', 'impact': 'Moderate', 'detail': f"Vehicle age of {vehicle_age} years increases repair probability."})
    if commercial_use:
        contributing.append({'factor': 'Commercial Usage', 'impact': 'High', 'detail': 'Commercial asset usage increases operational exposure.'})
    if disaster_zone:
        contributing.append({'factor': 'Natural Disaster Zone', 'impact': 'High', 'detail': 'Property located in elevated flood/seismic zone.'})
    if high_occ_risk:
        contributing.append({'factor': 'Occupation Risk', 'impact': 'High', 'detail': 'High-hazard occupation declared.'})

    explanation = (
        f"Local advisory {engine_label} assigned an illustrative {band} risk score of {score}/100 "
        f"for {cat} coverage of ₹{row['coverage_amount']:,.0f} over {row['duration_years']} year(s). "
        f"Primary drivers: {', '.join(c['factor'] for c in contributing[:3])}. "
        f"This score is strictly advisory and does not replace human underwriting review."
    )

    top_driver = contributing[0]['factor'] if contributing else 'Baseline Profile'
    return {
        'risk_score': score,
        'risk_category': band,
        'top_risk_driver': top_driver,
        'contributing_factors': contributing,
        'explanation': explanation,
        'model_version': MODEL_VERSION,
        'engine': engine_label,
        'is_advisory': True,
    }
