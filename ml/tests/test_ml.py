import os, tempfile
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from ml.preprocessing.features import FEATURES, extract_features, CLASSES
from ml.training.train import train_model
from ml.evaluation.evaluate import evaluate
from ml.inference.predict import predict

def _data():
    rng = np.random.RandomState(0)
    X = rng.rand(120, len(FEATURES))
    y = np.array(["water"]*40 + ["builtup"]*40 + ["vegetation"]*40)
    return X, y

def test_extract_features():
    row = extract_features({"mndwi":0.5,"ndvi":0.2})
    assert len(row) == len(FEATURES)
    assert row[FEATURES.index("mndwi")] == 0.5

def test_training_and_serialization():
    X, y = _data()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "m.joblib")
        clf, metrics = train_model(X, y, path)
        assert os.path.exists(path)
        assert "per_class" in metrics and "confusion_matrix" in metrics
        assert len(metrics["confusion_matrix"]) == 3

def test_inference_and_uncertainty():
    X, y = _data()
    clf = RandomForestClassifier(n_estimators=20, random_state=1).fit(X, y)
    bundle = {"model": clf, "features": FEATURES}
    out = predict(bundle, [{f: 0.0 for f in FEATURES}])
    assert 0 <= out[0]["confidence"] <= 1
    assert out[0]["class"] in CLASSES

def test_unknown_class_handling():
    assert "other" in CLASSES
