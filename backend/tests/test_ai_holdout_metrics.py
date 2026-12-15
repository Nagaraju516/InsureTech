import pytest

from ai_engine.training.evaluate_models import evaluate_local_models


@pytest.mark.ai
def test_evaluate_local_models_returns_valid_holdout_metrics():
    metrics = evaluate_local_models()
    assert 'backend' in metrics

    risk = metrics['risk_assessment_metrics']
    assert risk['holdout_samples'] == 160
    assert risk['mae'] >= 0.0
    assert risk['rmse'] >= risk['mae']

    fraud = metrics['fraud_detection_metrics']
    assert fraud['holdout_samples'] == 160
    assert 0.0 <= fraud['accuracy'] <= 1.0
    assert 0.0 <= fraud['precision'] <= 1.0
    assert 0.0 <= fraud['recall'] <= 1.0
    assert 0.0 <= fraud['f1_score'] <= 1.0
    cm = fraud['confusion_matrix']
    assert cm['tp'] + cm['fp'] + cm['tn'] + cm['fn'] == 160
